"""
Parse Apple's official WiFi/Ethernet specifications table.
Apple provides detailed WiFi specs including PHY rates, channel widths, and spatial streams.
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
import re


def parse_apple_wifi_table():
    """
    Parse Apple's official WiFi specifications page.
    URL: https://support.apple.com/guide/deployment/wi-fi-ethernet-specifications-apple-devices-dep268652e6c/web
    """
    url = "https://support.apple.com/guide/deployment/wi-fi-ethernet-specifications-apple-devices-dep268652e6c/web"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    apple_data = []
    
    try:
        print("Fetching Apple WiFi specifications page...")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find the specifications table
        # Apple's page structure may vary, try multiple approaches
        tables = soup.find_all('table')
        
        if not tables:
            # Try finding div-based tables or structured data
            tables = soup.find_all(['div', 'section'], class_=re.compile(r'table|spec', re.I))
        
        found_data = False
        
        for table in tables:
            rows = table.find_all('tr')
            
            if len(rows) < 2:  # Need at least header + 1 data row
                continue
            
            # Try to identify header row
            header_row = rows[0]
            headers_text = [th.get_text().strip() for th in header_row.find_all(['th', 'td'])]
            
            # Look for WiFi-related headers
            if any('wi-fi' in h.lower() or 'wifi' in h.lower() or 'device' in h.lower() for h in headers_text):
                found_data = True
                print(f"Found table with {len(rows)} rows")
                
                # Parse data rows
                for row in rows[1:]:
                    cols = row.find_all(['td', 'th'])
                    if len(cols) >= 2:
                        device_name = cols[0].get_text().strip()
                        
                        # Extract WiFi information from columns
                        wifi_info = {}
                        for i, header in enumerate(headers_text):
                            if i < len(cols):
                                col_text = cols[i].get_text().strip()
                                header_lower = header.lower()
                                
                                if 'device' in header_lower or 'model' in header_lower:
                                    wifi_info['model'] = col_text
                                elif 'wi-fi' in header_lower or 'wifi' in header_lower:
                                    wifi_info['wifi_standard'] = col_text
                                elif 'phy' in header_lower or 'rate' in header_lower:
                                    wifi_info['max_phy_rate'] = col_text
                                elif 'channel' in header_lower or 'width' in header_lower:
                                    wifi_info['channel_width'] = col_text
                                elif 'spatial' in header_lower or 'stream' in header_lower or 'mimo' in header_lower:
                                    wifi_info['spatial_streams'] = col_text
                                elif 'band' in header_lower or 'frequency' in header_lower:
                                    wifi_info['bands'] = col_text
                        
                        # Create structured record
                        if device_name:
                            apple_data.append({
                                'brand': 'Apple',
                                'model': wifi_info.get('model', device_name),
                                'wifi_standard': wifi_info.get('wifi_standard', ''),
                                'max_phy_rate': wifi_info.get('max_phy_rate', ''),
                                'channel_width': wifi_info.get('channel_width', ''),
                                'spatial_streams': wifi_info.get('spatial_streams', ''),
                                'bands': wifi_info.get('bands', ''),
                                'wlan_raw': _format_apple_wifi_raw(wifi_info),
                                'source': 'apple_official'
                            })
                
                break  # Found and parsed table
        
        # Fallback: Try to extract from text content if table parsing fails
        if not found_data:
            print("Table not found, attempting text-based extraction...")
            page_text = soup.get_text()
            
            # Look for device listings in text
            device_patterns = [
                r'(iPhone\s+\d+[^\n]*)',
                r'(iPad[^\n]*)',
                r'(Mac[^\n]*)',
                r'(Apple\s+Watch[^\n]*)'
            ]
            
            for pattern in device_patterns:
                matches = re.finditer(pattern, page_text, re.IGNORECASE)
                for match in matches:
                    device_text = match.group(1)
                    # Try to extract WiFi info from surrounding text
                    context_start = max(0, match.start() - 200)
                    context_end = min(len(page_text), match.end() + 200)
                    context = page_text[context_start:context_end]
                    
                    wifi_match = re.search(r'(802\.11[^\s]+|Wi-Fi\s+\d+|WiFi\s+\d+)', context, re.I)
                    if wifi_match:
                        apple_data.append({
                            'brand': 'Apple',
                            'model': device_text.strip(),
                            'wlan_raw': wifi_match.group(1),
                            'source': 'apple_official'
                        })
        
        # Save raw data
        if apple_data:
            df = pd.DataFrame(apple_data)
            df.to_csv('raw_apple_wifi.csv', index=False, encoding='utf-8')
            print(f"[OK] Apple: {len(df)} devices saved to raw_apple_wifi.csv")
        else:
            print("[WARNING] Apple: No data extracted. Page structure may have changed.")
            # Create empty file
            pd.DataFrame(columns=['brand', 'model', 'wlan_raw', 'source']).to_csv(
                'raw_apple_wifi.csv', index=False
            )
            
    except Exception as e:
        print(f"Error parsing Apple WiFi table: {e}")
        # Create empty file to prevent pipeline failure
        pd.DataFrame(columns=['brand', 'model', 'wlan_raw', 'source']).to_csv(
            'raw_apple_wifi.csv', index=False
        )


def _format_apple_wifi_raw(wifi_info):
    """
    Format Apple WiFi info into raw text format for consistency.
    """
    parts = []
    if wifi_info.get('wifi_standard'):
        parts.append(wifi_info['wifi_standard'])
    if wifi_info.get('max_phy_rate'):
        parts.append(f"Max PHY: {wifi_info['max_phy_rate']}")
    if wifi_info.get('channel_width'):
        parts.append(f"Channel: {wifi_info['channel_width']}")
    if wifi_info.get('spatial_streams'):
        parts.append(f"MIMO: {wifi_info['spatial_streams']}")
    if wifi_info.get('bands'):
        parts.append(f"Bands: {wifi_info['bands']}")
    
    return ' | '.join(parts) if parts else ''


if __name__ == "__main__":
    parse_apple_wifi_table()

