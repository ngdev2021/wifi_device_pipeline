"""
Analyze what data we have and what's missing for WiFi troubleshooting.
"""
import json
import pandas as pd
import os

def analyze_data_quality():
    """
    Analyze the quality and completeness of our data sources.
    """
    print("=" * 100)
    print("Data Quality Analysis - WiFi Device Pipeline")
    print("=" * 100)
    
    # 1. Check TechSpecs cache
    print("\n1. TECHSPECS CACHE ANALYSIS")
    print("-" * 100)
    cache_file = 'techspecs_products_cache.json'
    if os.path.exists(cache_file):
        with open(cache_file, 'r', encoding='utf-8') as f:
            products = json.load(f)
        
        print(f"Total products in cache: {len(products)}")
        
        # Check sample product structure
        sample = products[0]
        print(f"\nSample product keys: {list(sample.keys())}")
        
        # Check for WiFi-related fields
        wifi_fields = []
        for key in sample.keys():
            if any(term in str(key).lower() for term in ['wifi', 'wlan', 'wireless', 'connectivity', 'network']):
                wifi_fields.append(key)
        
        if wifi_fields:
            print(f"WiFi-related fields found: {wifi_fields}")
        else:
            print("NO WiFi-related fields found in cache structure")
        
        # Check for nested structures that might contain WiFi
        has_inside = 'Inside' in sample
        has_design = 'Design' in sample
        has_specs = 'specifications' in sample
        
        print(f"\nNested structures:")
        print(f"  'Inside' section: {'YES' if has_inside else 'NO'}")
        print(f"  'Design' section: {'YES' if has_design else 'NO'}")
        print(f"  'specifications' section: {'YES' if has_specs else 'NO'}")
        
        if not (has_inside or has_design or has_specs):
            print("\n[WARNING] Cache contains only basic metadata (Brand, Model, Category, etc.)")
            print("          WiFi specifications are NOT in the cached data.")
            print("          To get WiFi info, we would need to call /products/:id for each product")
            print("          (which would cost many API credits).")
    else:
        print(f"[ERROR] {cache_file} not found")
    
    # 2. Check Master CSV
    print("\n\n2. MASTER CSV ANALYSIS")
    print("-" * 100)
    master_file = 'master_wifi_devices.csv'
    if os.path.exists(master_file):
        df = pd.read_csv(master_file, encoding='utf-8')
        print(f"Total devices: {len(df)}")
        
        print("\nWiFi Standard Support:")
        for std in ['wifi4', 'wifi5', 'wifi6', 'wifi6e', 'wifi7']:
            if std in df.columns:
                count = df[std].sum() if df[std].dtype == bool else (df[std] == True).sum()
                print(f"  {std.upper()}: {count} devices ({count/len(df)*100:.1f}%)")
        
        print("\nData Completeness:")
        if 'wlan_raw' in df.columns:
            explicit_wifi = df[df['wlan_raw'] != ''].shape[0]
            inferred_wifi = len(df) - explicit_wifi
            print(f"  Devices with explicit WiFi data: {explicit_wifi} ({explicit_wifi/len(df)*100:.1f}%)")
            print(f"  Devices with inferred WiFi data: {inferred_wifi} ({inferred_wifi/len(df)*100:.1f}%)")
        
        if 'wifi_chipset' in df.columns:
            chipset_count = df['wifi_chipset'].notna().sum()
            print(f"  Devices with chipset info: {chipset_count} ({chipset_count/len(df)*100:.1f}%)")
        
        if 'mimo_streams' in df.columns:
            mimo_known = (df['mimo_streams'] != 'unknown').sum()
            print(f"  Devices with MIMO info: {mimo_known} ({mimo_known/len(df)*100:.1f}%)")
        
        if 'channel_width' in df.columns:
            channel_known = (df['channel_width'] != 'unknown').sum()
            print(f"  Devices with channel width info: {channel_known} ({channel_known/len(df)*100:.1f}%)")
        
        if 'max_phy_rate' in df.columns:
            phy_known = df['max_phy_rate'].notna().sum()
            print(f"  Devices with PHY rate info: {phy_known} ({phy_known/len(df)*100:.1f}%)")
        
        print("\nSource Breakdown:")
        if 'source' in df.columns:
            source_counts = df['source'].value_counts()
            for source, count in source_counts.items():
                print(f"  {source}: {count} devices ({count/len(df)*100:.1f}%)")
        
        print("\nBrand Breakdown (Top 10):")
        if 'brand' in df.columns:
            brand_counts = df['brand'].value_counts().head(10)
            for brand, count in brand_counts.items():
                print(f"  {brand}: {count} devices")
    else:
        print(f"[ERROR] {master_file} not found")
    
    # 3. Summary and Recommendations
    print("\n\n3. SUMMARY & RECOMMENDATIONS")
    print("-" * 100)
    print("\nWhat we HAVE:")
    print("  - 24,900 product records with basic metadata (Brand, Model, Category)")
    print("  - 11,658 unique devices in master CSV")
    print("  - Chipset inference for some devices (via chipset_mapping.py)")
    print("  - Conservative WiFi 5 defaults for devices without explicit data")
    
    print("\nWhat we're MISSING:")
    print("  - Explicit WiFi specifications from TechSpecs (not in cache)")
    print("  - Detailed WiFi specs (MIMO, channel width, PHY rates) for most devices")
    print("  - WiFi chipset/NIC information for most devices")
    print("  - Frequency band details (2.4GHz, 5GHz, 6GHz support)")
    
    print("\nWhat we CAN DO:")
    print("  1. Use chipset mappings to infer WiFi capabilities (already doing this)")
    print("  2. Fetch full product details from TechSpecs API (costs credits)")
    print("  3. Scrape other sources (GSMArena, PhoneScoop, vendor sites)")
    print("  4. Use the data we have with conservative defaults for troubleshooting")
    
    print("\nCONCLUSION:")
    print("  The cached TechSpecs data does NOT contain WiFi specifications.")
    print("  We're using chipset inference and defaults to fill the gaps.")
    print("  For accurate WiFi troubleshooting, we need:")
    print("    - More explicit WiFi data from other sources")
    print("    - Or fetch full product details from TechSpecs (expensive)")
    print("    - Or expand chipset mappings database")


if __name__ == '__main__':
    analyze_data_quality()

