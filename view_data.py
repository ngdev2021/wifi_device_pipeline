"""
View and analyze the master WiFi devices database.
Displays data in readable table format with summary statistics.
"""
import pandas as pd
import sys


def view_master_data():
    """
    Load and display the master WiFi devices CSV in a readable format.
    """
    try:
        # Load the master CSV
        df = pd.read_csv('master_wifi_devices.csv', encoding='utf-8')
        
        print("=" * 80)
        print("WiFi Device Database - Current Data Overview")
        print("=" * 80)
        print(f"\nTotal devices: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        
        # Display column names
        print("\n" + "-" * 80)
        print("Available Columns:")
        print("-" * 80)
        for i, col in enumerate(df.columns, 1):
            print(f"  {i:2d}. {col}")
        
        # Summary statistics
        print("\n" + "-" * 80)
        print("Summary Statistics:")
        print("-" * 80)
        
        # WiFi standards
        if 'wifi4' in df.columns:
            print(f"\nWiFi Standards Support:")
            print(f"  WiFi 4: {df['wifi4'].sum()} devices")
            print(f"  WiFi 5: {df['wifi5'].sum()} devices")
            print(f"  WiFi 6: {df['wifi6'].sum()} devices")
            print(f"  WiFi 6E: {df['wifi6e'].sum()} devices")
            print(f"  WiFi 7: {df['wifi7'].sum()} devices")
        
        # Frequency bands
        if 'band_2_4ghz' in df.columns:
            print(f"\nFrequency Band Support:")
            print(f"  2.4 GHz: {df['band_2_4ghz'].sum()} devices")
            print(f"  5 GHz: {df['band_5ghz'].sum()} devices")
            print(f"  6 GHz: {df['band_6ghz'].sum()} devices")
        
        # Chipset vendors
        if 'wifi_vendor' in df.columns:
            print(f"\nWiFi Chipset Vendors:")
            vendor_counts = df['wifi_vendor'].value_counts()
            for vendor, count in vendor_counts.items():
                if pd.notna(vendor):
                    print(f"  {vendor}: {count} devices")
        
        # Brands
        if 'brand' in df.columns:
            print(f"\nBrands:")
            brand_counts = df['brand'].value_counts()
            for brand, count in brand_counts.items():
                print(f"  {brand}: {count} devices")
        
        # Sources
        if 'source' in df.columns:
            print(f"\nData Sources:")
            source_counts = df['source'].value_counts()
            for source, count in source_counts.items():
                print(f"  {source}: {count} devices")
        
        # Display the actual data
        print("\n" + "=" * 80)
        print("Device Data Table:")
        print("=" * 80)
        
        # Select key columns for display
        key_columns = []
        for col in ['brand', 'model', 'wifi4', 'wifi5', 'wifi6', 'wifi6e', 'wifi7',
                    'band_2_4ghz', 'band_5ghz', 'band_6ghz', 'mimo_streams',
                    'wifi_vendor', 'wifi_chipset', 'mu_mimo', 'dfs_support', 'source']:
            if col in df.columns:
                key_columns.append(col)
        
        # Display with truncated model names for readability
        display_df = df[key_columns].copy()
        
        # Truncate long model names
        if 'model' in display_df.columns:
            display_df['model'] = display_df['model'].apply(
                lambda x: str(x)[:50] + '...' if len(str(x)) > 50 else str(x)
            )
        
        # Set pandas display options
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        pd.set_option('display.max_colwidth', 50)
        pd.set_option('display.max_rows', None)
        
        print("\n")
        print(display_df.to_string(index=False))
        
        # Show full model names separately
        print("\n" + "=" * 80)
        print("Full Device Information:")
        print("=" * 80)
        for idx, row in df.iterrows():
            print(f"\n[{idx + 1}] {row.get('brand', 'Unknown')} - {row.get('model', 'Unknown')[:100]}")
            if 'wifi_vendor' in row and pd.notna(row.get('wifi_vendor')):
                print(f"    Chipset: {row.get('wifi_vendor', 'N/A')} {row.get('wifi_chipset', '')}")
            if 'mimo_streams' in row and pd.notna(row.get('mimo_streams')):
                print(f"    MIMO: {row.get('mimo_streams', 'N/A')}")
            if 'channel_width' in row and pd.notna(row.get('channel_width')):
                print(f"    Channel Width: {row.get('channel_width', 'N/A')}")
            if 'max_phy_rate' in row and pd.notna(row.get('max_phy_rate')):
                print(f"    Max PHY: {row.get('max_phy_rate', 'N/A')}")
            if 'troubleshooting_notes' in row and pd.notna(row.get('troubleshooting_notes')):
                notes = str(row.get('troubleshooting_notes', ''))[:200]
                if notes:
                    print(f"    Notes: {notes}...")
        
        print("\n" + "=" * 80)
        print("Data Quality Check:")
        print("=" * 80)
        
        # Check for missing data
        missing_data = {}
        for col in key_columns:
            missing = df[col].isna().sum()
            if missing > 0:
                missing_data[col] = missing
        
        if missing_data:
            print("\nColumns with missing data:")
            for col, count in missing_data.items():
                print(f"  {col}: {count} missing values ({count/len(df)*100:.1f}%)")
        else:
            print("\nNo missing data in key columns!")
        
        print("\n" + "=" * 80)
        
    except FileNotFoundError:
        print("ERROR: master_wifi_devices.csv not found!")
        print("Please run the pipeline first: python run_pipeline.py")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    view_master_data()

