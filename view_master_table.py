"""
Display master_wifi_devices.csv in a readable table format.
"""
import pandas as pd
import os

def view_master_table(max_rows=50, filter_brand=None, filter_wifi=None):
    """
    Display master WiFi devices table.
    
    Args:
        max_rows: Maximum number of rows to display
        filter_brand: Filter by brand name (case-insensitive)
        filter_wifi: Filter by WiFi standard (e.g., 'wifi6', 'wifi7')
    """
    csv_file = 'master_wifi_devices.csv'
    
    if not os.path.exists(csv_file):
        print(f"[ERROR] {csv_file} not found. Please run the pipeline first.")
        return
    
    print("=" * 100)
    print("Master WiFi Devices Table")
    print("=" * 100)
    
    try:
        df = pd.read_csv(csv_file, encoding='utf-8')
        print(f"\nTotal devices: {len(df)}")
        
        # Apply filters
        if filter_brand:
            df = df[df['brand'].str.lower().str.contains(filter_brand.lower(), na=False)]
            print(f"Filtered by brand '{filter_brand}': {len(df)} devices")
        
        if filter_wifi:
            wifi_col = filter_wifi.lower()
            if wifi_col in df.columns:
                df = df[df[wifi_col] == True]
                print(f"Filtered by {filter_wifi}: {len(df)} devices")
        
        if len(df) == 0:
            print("\n[WARNING] No devices match the filters.")
            return
        
        # Select key columns for display
        display_cols = [
            'brand', 'model', 'wifi4', 'wifi5', 'wifi6', 'wifi6e', 'wifi7',
            'band_2_4ghz', 'band_5ghz', 'band_6ghz',
            'mimo_streams', 'channel_width', 'max_phy_rate',
            'wifi_vendor', 'wifi_chipset'
        ]
        
        # Only include columns that exist
        available_cols = [col for col in display_cols if col in df.columns]
        df_display = df[available_cols].head(max_rows)
        
        # Format boolean columns for better readability
        for col in ['wifi4', 'wifi5', 'wifi6', 'wifi6e', 'wifi7', 
                    'band_2_4ghz', 'band_5ghz', 'band_6ghz']:
            if col in df_display.columns:
                df_display[col] = df_display[col].apply(lambda x: 'Yes' if x == True else 'No' if x == False else '')
        
        print(f"\nDisplaying first {min(max_rows, len(df_display))} devices:\n")
        print(df_display.to_string(index=False))
        
        # Summary statistics
        print("\n" + "=" * 100)
        print("Summary Statistics")
        print("=" * 100)
        
        print("\nBy Brand (Top 10):")
        brand_counts = df['brand'].value_counts().head(10)
        for brand, count in brand_counts.items():
            print(f"  {brand}: {count} devices")
        
        print("\nWiFi Standard Support:")
        for std in ['wifi4', 'wifi5', 'wifi6', 'wifi6e', 'wifi7']:
            if std in df.columns:
                count = df[std].sum() if df[std].dtype == bool else (df[std] == True).sum()
                print(f"  {std.upper()}: {count} devices")
        
        print("\nFrequency Band Support:")
        for band in ['band_2_4ghz', 'band_5ghz', 'band_6ghz']:
            if band in df.columns:
                count = df[band].sum() if df[band].dtype == bool else (df[band] == True).sum()
                band_name = band.replace('band_', '').replace('_', '.').upper()
                print(f"  {band_name}: {count} devices")
        
        print("\nWiFi Chipset Vendors (Top 5):")
        if 'wifi_vendor' in df.columns:
            vendor_counts = df['wifi_vendor'].value_counts().head(5)
            for vendor, count in vendor_counts.items():
                if pd.notna(vendor):
                    print(f"  {vendor}: {count} devices")
        
        print("\nMIMO Streams Distribution:")
        if 'mimo_streams' in df.columns:
            mimo_counts = df['mimo_streams'].value_counts().head(5)
            for mimo, count in mimo_counts.items():
                if pd.notna(mimo):
                    print(f"  {mimo}: {count} devices")
        
    except Exception as e:
        print(f"[ERROR] Error reading {csv_file}: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    import sys
    
    # Parse command line arguments
    max_rows = 50
    filter_brand = None
    filter_wifi = None
    
    if len(sys.argv) > 1:
        try:
            max_rows = int(sys.argv[1])
        except ValueError:
            pass
    
    if len(sys.argv) > 2:
        filter_brand = sys.argv[2]
    
    if len(sys.argv) > 3:
        filter_wifi = sys.argv[3]
    
    view_master_table(max_rows=max_rows, filter_brand=filter_brand, filter_wifi=filter_wifi)

