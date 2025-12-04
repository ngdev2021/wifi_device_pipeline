"""
Normalize WiFi specifications from multiple sources and create master CSV.
Handles deduplication, source priority, and structured WiFi capability mapping.
"""
import pandas as pd
import re
import os
from chipset_mapping import identify_chipset, calculate_theoretical_phy, classify_range, CHIPSET_CAPABILITIES


def normalize_wifi(df_row):
    """
    Convert raw WiFi text into structured fields.
    Handles formats like 'Wi-Fi 802.11 a/b/g/n/ac/ax, dual-band' → structured fields.
    If no WiFi info is provided, attempts to infer from chipset mappings.
    """
    wlan = str(df_row.get('wlan_raw', '')).lower()
    
    # If no WiFi info, try to infer from chipset
    if not wlan or wlan in ['nan', 'none', '']:
        brand = str(df_row.get('brand', '')).strip()
        model = str(df_row.get('model', '')).strip()
        soc = str(df_row.get('soc', '')).strip() if 'soc' in df_row else None
        
        # Try chipset inference
        chipset_info = identify_chipset(brand, model, soc, '')
        if chipset_info and chipset_info.get('wifi_chipset'):
            # Look up chipset capabilities to determine WiFi standard
            chipset_name = chipset_info.get('wifi_chipset')
            if chipset_name in CHIPSET_CAPABILITIES:
                caps = CHIPSET_CAPABILITIES[chipset_name]
                if caps.get('wifi7'):
                    wlan = 'Wi-Fi 7'
                elif caps.get('wifi6e'):
                    wlan = 'Wi-Fi 6E'
                elif caps.get('wifi6'):
                    wlan = 'Wi-Fi 6'
                elif caps.get('wifi5'):
                    wlan = 'Wi-Fi 5'
                elif caps.get('wifi4'):
                    wlan = 'Wi-Fi 4'
                else:
                    wlan = 'Wi-Fi 5'  # Default
            else:
                wlan = 'Wi-Fi 5'  # Default if chipset not in capabilities DB
        else:
            # Still return None if we can't infer anything and no brand/model
            if not brand and not model:
                return None
            # For devices with brand/model but no chipset match, use conservative defaults
            wlan = 'Wi-Fi 5'  # Conservative default for unknown devices
    
    # Parse WiFi standards
    standards = {
        'wifi4': bool(re.search(r'\b(802\.11n|wifi\s*4|wi-fi\s*4)\b', wlan, re.I)),
        'wifi5': bool(re.search(r'\b(802\.11ac|wifi\s*5|wi-fi\s*5)\b', wlan, re.I)),
        'wifi6': bool(re.search(r'\b(802\.11ax|wifi\s*6|wi-fi\s*6)(?!e)\b', wlan, re.I)),
        'wifi6e': bool(re.search(r'\b(802\.11ax|wifi\s*6e|wi-fi\s*6e|6ghz)\b', wlan, re.I)),
        'wifi7': bool(re.search(r'\b(802\.11be|wifi\s*7|wi-fi\s*7|802\.11be)\b', wlan, re.I))
    }
    
    # If no explicit standard found, try legacy detection
    if not any(standards.values()):
        if 'n' in wlan and 'ac' not in wlan and 'ax' not in wlan:
            standards['wifi4'] = True
        if 'ac' in wlan:
            standards['wifi5'] = True
        if 'ax' in wlan and '6e' not in wlan:
            standards['wifi6'] = True
    
    # Parse frequency bands
    bands = {
        '2.4ghz': True,  # Assume 2.4GHz support for modern devices
        '5ghz': bool(re.search(r'\b(5ghz|5\s*ghz|dual|tri)\b', wlan, re.I)) or 'ac' in wlan or 'ax' in wlan,
        '6ghz': bool(re.search(r'\b(6ghz|6\s*ghz|6e|6\s*ghz)\b', wlan, re.I))
    }
    
    # If dual-band or tri-band mentioned, assume 2.4 and 5GHz
    if 'dual' in wlan or 'tri' in wlan:
        bands['2.4ghz'] = True
        bands['5ghz'] = True
    
    # Extract MIMO configuration
    mimo_streams = _extract_mimo(wlan)
    
    # Extract channel width
    channel_width = _extract_channel_width(wlan)
    
    # Extract max PHY rate (if mentioned)
    max_phy = _extract_max_phy(wlan)
    
    # Determine highest WiFi standard for calculations
    highest_standard = None
    if standards['wifi7']:
        highest_standard = 'wifi7'
    elif standards['wifi6e']:
        highest_standard = 'wifi6e'
    elif standards['wifi6']:
        highest_standard = 'wifi6'
    elif standards['wifi5']:
        highest_standard = 'wifi5'
    elif standards['wifi4']:
        highest_standard = 'wifi4'
    
    # Calculate theoretical PHY if not explicitly mentioned
    calculated_phy = None
    if not max_phy and highest_standard and mimo_streams != 'unknown' and channel_width != 'unknown':
        # Try to calculate for 5GHz (most common)
        if bands['5ghz']:
            calculated_phy = calculate_theoretical_phy(highest_standard, mimo_streams, channel_width, '5ghz')
    
    # Use calculated PHY if explicit not found
    final_phy = max_phy if max_phy else (f"{calculated_phy} Mbps" if calculated_phy else None)
    
    # Identify WiFi chipset/NIC
    brand = str(df_row.get('brand', '')).strip()
    model = str(df_row.get('model', '')).strip()
    soc = str(df_row.get('soc', '')).strip() if 'soc' in df_row else None
    chipset_info = identify_chipset(brand, model, soc, wlan)
    
    # Infer channel width from standard if not explicit
    if channel_width == 'unknown' and highest_standard:
        channel_width = _infer_channel_width(highest_standard, wlan)
    
    # Classify range for each band
    range_2_4ghz = classify_range('2.4ghz', highest_standard, mimo_streams) if bands['2.4ghz'] else None
    range_5ghz = classify_range('5ghz', highest_standard, mimo_streams) if bands['5ghz'] else None
    range_6ghz = classify_range('6ghz', highest_standard, mimo_streams) if bands['6ghz'] else None
    
    # Determine source priority
    source = str(df_row.get('source', '')).lower()
    source_priority_map = {
        'apple_official': 1,
        'samsung_us_official': 2,
        'techspecs_api': 3,
        'phonescoop': 4,
        'gsmarena': 5
    }
    source_priority = source_priority_map.get(source, 5)
    
    return {
        'brand': brand,
        'model': model,
        'wifi4': standards['wifi4'],
        'wifi5': standards['wifi5'],
        'wifi6': standards['wifi6'],
        'wifi6e': standards['wifi6e'],
        'wifi7': standards['wifi7'],
        'band_2_4ghz': bands['2.4ghz'],
        'band_5ghz': bands['5ghz'],
        'band_6ghz': bands['6ghz'],
        'mimo_streams': mimo_streams,
        'mu_mimo': chipset_info.get('mu_mimo'),
        'channel_width': channel_width,
        'max_phy_rate': final_phy,
        'wifi_vendor': chipset_info.get('wifi_vendor'),
        'wifi_chipset': chipset_info.get('wifi_chipset'),
        'dfs_support': chipset_info.get('dfs_support'),
        'range_2_4ghz': range_2_4ghz,
        'range_5ghz': range_5ghz,
        'range_6ghz': range_6ghz,
        'wlan_raw': wlan,
        'source': source,
        'source_priority': source_priority,
        'us_carrier': df_row.get('us_carrier', False) if 'us_carrier' in df_row else None
    }


def _extract_mimo(wlan_text):
    """
    Extract MIMO configuration from WiFi text.
    Returns format like '2x2', '1x1', '4x4', or 'multi'.
    """
    # Look for explicit MIMO notation
    mimo_patterns = [
        r'(\d+)x(\d+)\s*mimo',
        r'mimo\s*(\d+)x(\d+)',
        r'(\d+)\s*x\s*(\d+)',
        r'(\d+)\s*stream'
    ]
    
    for pattern in mimo_patterns:
        match = re.search(pattern, wlan_text, re.I)
        if match:
            if len(match.groups()) >= 2:
                return f"{match.group(1)}x{match.group(2)}"
            elif len(match.groups()) == 1:
                streams = match.group(1)
                return f"{streams}x{streams}"
    
    # Infer from context
    if '4x4' in wlan_text or '4 stream' in wlan_text:
        return '4x4'
    elif '3x3' in wlan_text or '3 stream' in wlan_text:
        return '3x3'
    elif '2x2' in wlan_text or '2 stream' in wlan_text:
        return '2x2'
    elif 'mimo' in wlan_text.lower():
        return 'multi'
    
    return 'unknown'


def _extract_channel_width(wlan_text):
    """
    Extract supported channel widths (20, 40, 80, 160, 320 MHz).
    """
    widths = []
    width_patterns = [
        (r'320\s*mhz', '320'),
        (r'160\s*mhz', '160'),
        (r'80\s*mhz', '80'),
        (r'40\s*mhz', '40'),
        (r'20\s*mhz', '20')
    ]
    
    for pattern, width in width_patterns:
        if re.search(pattern, wlan_text, re.I):
            widths.append(width)
    
    return ', '.join(widths) if widths else 'unknown'


def _extract_max_phy(wlan_text):
    """
    Extract maximum PHY rate if mentioned (e.g., '1200 Mbps', '866 Mbps').
    """
    phy_patterns = [
        r'(\d+)\s*mbps',
        r'(\d+)\s*gbps',
        r'phy[:\s]+(\d+)',
        r'max[:\s]+(\d+)',
        r'up\s+to\s+(\d+)\s*mbps',
        r'(\d+)\s*mb/s'
    ]
    
    max_rate = 0
    for pattern in phy_patterns:
        matches = re.finditer(pattern, wlan_text, re.I)
        for match in matches:
            rate = int(match.group(1))
            # Convert Gbps to Mbps
            if 'gbps' in pattern or 'gb/s' in pattern.lower():
                rate = rate * 1000
            if rate > max_rate and rate < 100000:  # Sanity check (max ~100 Gbps)
                max_rate = rate
    
    return str(max_rate) + ' Mbps' if max_rate > 0 else None


def _infer_channel_width(wifi_standard, wlan_text):
    """
    Infer channel width from WiFi standard if not explicitly mentioned.
    """
    wlan_lower = wlan_text.lower()
    
    # Check for explicit mentions first
    if '320' in wlan_lower or '320mhz' in wlan_lower:
        return '320'
    if '160' in wlan_lower or '160mhz' in wlan_lower:
        return '160'
    if '80' in wlan_lower or '80mhz' in wlan_lower:
        return '80'
    if '40' in wlan_lower or '40mhz' in wlan_lower:
        return '40'
    
    # Infer from standard
    if wifi_standard == 'wifi7':
        return '320'  # WiFi 7 supports up to 320MHz
    elif wifi_standard == 'wifi6e':
        return '160'  # WiFi 6E typically supports 160MHz
    elif wifi_standard == 'wifi6':
        return '80'   # WiFi 6 commonly uses 80MHz
    elif wifi_standard == 'wifi5':
        return '80'   # WiFi 5 (ac) commonly uses 80MHz
    elif wifi_standard == 'wifi4':
        return '40'   # WiFi 4 (n) commonly uses 40MHz
    
    return 'unknown'


def upsert_master():
    """
    Load all raw CSVs, normalize, deduplicate, and create master CSV.
    """
    print("\nNormalizing and merging data from all sources...")
    
    # Load all raw CSVs
    source_files = {
        'raw_gsmarena.csv': 'gsmarena',
        'raw_phonescoop.csv': 'phonescoop',
        'raw_apple_wifi.csv': 'apple_official',
        'raw_samsung.csv': 'samsung_us_official',
        'raw_techspecs.csv': 'techspecs_api'
    }
    
    all_normalized = []
    source_counts = {}
    
    for csv_file, source_name in source_files.items():
        if os.path.exists(csv_file):
            try:
                df = pd.read_csv(csv_file, encoding='utf-8', on_bad_lines='skip')
                if len(df) > 0:
                    print(f"  Processing {csv_file}: {len(df)} records")
                    
                    # Normalize each row
                    normalized_rows = []
                    for idx, row in df.iterrows():
                        normalized = normalize_wifi(row)
                        if normalized:
                            normalized_rows.append(normalized)
                    
                    if normalized_rows:
                        normalized_df = pd.DataFrame(normalized_rows)
                        all_normalized.append(normalized_df)
                        source_counts[source_name] = len(normalized_df)
                        print(f"    [OK] Normalized {len(normalized_df)} records")
                else:
                    print(f"    [WARNING] {csv_file} is empty")
            except Exception as e:
                print(f"    [ERROR] Error processing {csv_file}: {e}")
        else:
            print(f"    [WARNING] {csv_file} not found")
    
    if not all_normalized:
        print("\n[WARNING] No data to process. Please run scrapers first.")
        return
    
    # Combine all normalized data
    print(f"\nCombining data from {len(all_normalized)} sources...")
    combined_df = pd.concat(all_normalized, ignore_index=True)
    print(f"  Total records: {len(combined_df)}")
    
    # Deduplicate: prefer higher priority sources
    print("\nDeduplicating by (brand, model)...")
    combined_df = combined_df.sort_values('source_priority', ascending=True)
    
    # Create canonical key for deduplication
    combined_df['canonical_key'] = (
        combined_df['brand'].str.lower().str.strip() + '|' + 
        combined_df['model'].str.lower().str.strip()
    )
    
    # Remove duplicates, keeping first (highest priority)
    before_dedup = len(combined_df)
    master_df = combined_df.drop_duplicates(subset='canonical_key', keep='first')
    after_dedup = len(master_df)
    
    print(f"  Removed {before_dedup - after_dedup} duplicates")
    print(f"  Final unique devices: {after_dedup}")
    
    # Add troubleshooting notes
    print("\nAdding troubleshooting notes...")
    master_df['troubleshooting_notes'] = ''
    
    # Samsung-specific notes
    samsung_mask = master_df['brand'].str.lower() == 'samsung'
    master_df.loc[samsung_mask, 'troubleshooting_notes'] = (
        'Check One UI WiFi optimizer; 6GHz requires WiFi 6E+ router; '
        'Verify carrier firmware supports 6GHz if applicable'
    )
    
    # Apple-specific notes
    apple_mask = master_df['brand'].str.lower() == 'apple'
    master_df.loc[apple_mask, 'troubleshooting_notes'] = (
        'Check iOS/iPadOS WiFi settings; Verify 6GHz support on device; '
        'Some models require iOS 16+ for WiFi 6E'
    )
    
    # WiFi 6E/7 specific notes
    wifi6e_mask = master_df['wifi6e'] == True
    master_df.loc[wifi6e_mask, 'troubleshooting_notes'] = (
        master_df.loc[wifi6e_mask, 'troubleshooting_notes'].astype(str) + 
        ' | Requires WiFi 6E router and 6GHz band enabled'
    )
    
    wifi7_mask = master_df['wifi7'] == True
    master_df.loc[wifi7_mask, 'troubleshooting_notes'] = (
        master_df.loc[wifi7_mask, 'troubleshooting_notes'].astype(str) + 
        ' | Requires WiFi 7 router; Verify 6GHz and 320MHz channel support'
    )
    
    # DFS support notes
    dfs_mask = master_df['dfs_support'] == True
    master_df.loc[dfs_mask, 'troubleshooting_notes'] = (
        master_df.loc[dfs_mask, 'troubleshooting_notes'].astype(str) + 
        ' | DFS channels available on 5GHz; May have connection delays during radar detection'
    )
    
    # MU-MIMO notes
    mu_mimo_mask = master_df['mu_mimo'] == True
    master_df.loc[mu_mimo_mask, 'troubleshooting_notes'] = (
        master_df.loc[mu_mimo_mask, 'troubleshooting_notes'].astype(str) + 
        ' | MU-MIMO capable; Ensure router supports MU-MIMO for optimal performance'
    )
    
    # Select and order final columns
    final_columns = [
        'brand', 'model', 'wifi4', 'wifi5', 'wifi6', 'wifi6e', 'wifi7',
        'band_2_4ghz', 'band_5ghz', 'band_6ghz',
        'mimo_streams', 'mu_mimo', 'channel_width', 'max_phy_rate',
        'wifi_vendor', 'wifi_chipset', 'dfs_support',
        'range_2_4ghz', 'range_5ghz', 'range_6ghz',
        'source', 'us_carrier', 'troubleshooting_notes', 'wlan_raw'
    ]
    
    # Only include columns that exist
    available_columns = [col for col in final_columns if col in master_df.columns]
    master_df = master_df[available_columns]
    
    # Sort by brand, then model
    master_df = master_df.sort_values(['brand', 'model'])
    
    # Save master CSV
    output_file = 'master_wifi_devices.csv'
    master_df.to_csv(output_file, index=False, encoding='utf-8')
    
    print(f"\n[OK] Master table saved to {output_file}")
    print(f"\nSummary by source:")
    for source, count in source_counts.items():
        print(f"  {source}: {count} devices")
    
    print(f"\nSummary by brand:")
    brand_counts = master_df['brand'].value_counts()
    for brand, count in brand_counts.head(10).items():
        print(f"  {brand}: {count} devices")
    
    print(f"\nWiFi standard support:")
    print(f"  WiFi 4: {master_df['wifi4'].sum()} devices")
    print(f"  WiFi 5: {master_df['wifi5'].sum()} devices")
    print(f"  WiFi 6: {master_df['wifi6'].sum()} devices")
    print(f"  WiFi 6E: {master_df['wifi6e'].sum()} devices")
    print(f"  WiFi 7: {master_df['wifi7'].sum()} devices")
    
    print(f"\n6GHz band support: {master_df['band_6ghz'].sum()} devices")


if __name__ == "__main__":
    upsert_master()

