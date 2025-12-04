"""
View all uncleaned/raw data from all sources in a single dataframe.
Combines data from all scrapers before normalization.
"""
import pandas as pd
import json
import os
from pathlib import Path


def load_all_raw_data():
    """
    Load all raw data from all sources into a single dataframe.
    """
    all_data = []
    
    print("=" * 80)
    print("Loading All Raw/Uncleaned Data from All Sources")
    print("=" * 80)
    
    # 1. TechSpecs cached data
    techspecs_cache = 'techspecs_products_cache.json'
    if os.path.exists(techspecs_cache):
        print(f"\n[1] Loading TechSpecs cache: {techspecs_cache}")
        try:
            with open(techspecs_cache, 'r', encoding='utf-8') as f:
                techspecs_data = json.load(f)
            
            print(f"    Found {len(techspecs_data)} products")
            
            for product in techspecs_data:
                # Extract basic info
                product_obj = product.get('Product', {}) if isinstance(product.get('Product'), dict) else {}
                product_id = (product.get('_id') or product.get('id') or 
                             product_obj.get('_id') or product_obj.get('id') or
                             product_obj.get('id', ''))
                brand = product_obj.get('Brand', '') or product.get('brand', '') or product.get('Brand', '')
                model = product_obj.get('Model', '') or product.get('model', '') or product.get('Model', '') or product.get('name', '')
                category = product_obj.get('Category', '') or product.get('category', '') or product.get('Category', '')
                release_date = product.get('Release Date', '') or product.get('release_date', '') or product.get('ReleaseDate', '')
                
                # Extract WiFi info
                wifi_info = extract_wifi_from_product(product)
                
                all_data.append({
                    'source': 'techspecs_api',
                    'brand': str(brand).strip(),
                    'model': str(model).strip(),
                    'category': str(category).strip(),
                    'release_date': str(release_date).strip() if release_date else '',
                    'wifi_raw': wifi_info.get('wifi_raw', ''),
                    'wifi_fields': ', '.join(wifi_info.get('wifi_fields', [])),
                    'product_id': str(product_id).strip(),
                    'raw_data': json.dumps(product, default=str)[:500]  # First 500 chars
                })
            
            print(f"    [OK] Added {len(techspecs_data)} TechSpecs products")
        except Exception as e:
            print(f"    [ERROR] Error loading TechSpecs cache: {e}")
    
    # 2. Raw CSV files from other scrapers
    raw_files = {
        'raw_gsmarena.csv': 'gsmarena',
        'raw_phonescoop.csv': 'phonescoop',
        'raw_apple_wifi.csv': 'apple_official',
        'raw_samsung.csv': 'samsung_us_official',
        'raw_techspecs.csv': 'techspecs_csv'  # If exists from old runs
    }
    
    for csv_file, source_name in raw_files.items():
        if os.path.exists(csv_file):
            print(f"\n[{len(all_data) + 1}] Loading {csv_file}")
            try:
                df = pd.read_csv(csv_file, encoding='utf-8', on_bad_lines='skip')
                if len(df) > 0:
                    print(f"    Found {len(df)} records")
                    
                    # Standardize columns
                    for idx, row in df.iterrows():
                        record = {
                            'source': source_name,
                            'brand': str(row.get('brand', '')).strip(),
                            'model': str(row.get('model', '')).strip(),
                            'category': str(row.get('category', '')).strip(),
                            'release_date': str(row.get('release_date', '')).strip() if pd.notna(row.get('release_date')) else '',
                            'wifi_raw': str(row.get('wlan_raw', '')).strip() if pd.notna(row.get('wlan_raw')) else '',
                            'wifi_fields': '',
                            'product_id': str(row.get('product_id', '')).strip() if 'product_id' in row else '',
                            'raw_data': str(row.to_dict())
                        }
                        all_data.append(record)
                    
                    print(f"    [OK] Added {len(df)} records from {source_name}")
                else:
                    print(f"    [WARNING] File is empty")
            except Exception as e:
                print(f"    [ERROR] Error loading {csv_file}: {e}")
    
    # Create combined dataframe
    if not all_data:
        print("\n[WARNING] No raw data found from any source!")
        return pd.DataFrame()
    
    df = pd.DataFrame(all_data)
    
    print("\n" + "=" * 80)
    print(f"Total Raw Records: {len(df)}")
    print("=" * 80)
    
    return df


def extract_wifi_from_product(product):
    """
    Extract WiFi information from product data (same as in fetch script).
    """
    wifi_info = {
        'wifi_raw': '',
        'wifi_fields': []
    }
    
    wifi_specs = []
    
    # Check 'Inside' section (most likely location)
    if 'Inside' in product and isinstance(product['Inside'], dict):
        inside = product['Inside']
        for key, value in inside.items():
            key_lower = str(key).lower()
            if any(term in key_lower for term in ['wifi', 'wlan', 'wireless', 'wi-fi']):
                wifi_info['wifi_fields'].append(key)
                if value:
                    wifi_specs.append(f"{key}: {value}")
    
    # Check 'Design' section
    if 'Design' in product and isinstance(product['Design'], dict):
        design = product['Design']
        for key, value in design.items():
            key_lower = str(key).lower()
            if any(term in key_lower for term in ['wifi', 'wlan', 'wireless', 'wi-fi']):
                wifi_info['wifi_fields'].append(key)
                if value:
                    wifi_specs.append(f"{key}: {value}")
    
    # Check top-level specifications
    if 'specifications' in product and isinstance(product['specifications'], dict):
        specs = product['specifications']
        for key, value in specs.items():
            key_lower = str(key).lower()
            if any(term in key_lower for term in ['wifi', 'wlan', 'wireless', 'wi-fi']):
                wifi_info['wifi_fields'].append(key)
                if value and not isinstance(value, (dict, list)):
                    wifi_specs.append(f"{key}: {value}")
    
    # Check top-level fields
    for key, value in product.items():
        if isinstance(key, str):
            key_lower = key.lower()
            if any(term in key_lower for term in ['wifi', 'wlan', 'wireless', 'wi-fi']):
                wifi_info['wifi_fields'].append(key)
                if value and not isinstance(value, (dict, list)):
                    wifi_specs.append(f"{key}: {value}")
    
    wifi_info['wifi_raw'] = ' | '.join(wifi_specs)
    
    return wifi_info


def display_dataframe_table(df):
    """
    Display the dataframe in a readable table format.
    """
    if df.empty:
        print("\n[ERROR] No data to display")
        return
    
    print("\n" + "=" * 80)
    print("All Raw Data - Summary Statistics")
    print("=" * 80)
    
    # Summary by source
    print("\nRecords by Source:")
    source_counts = df['source'].value_counts()
    for source, count in source_counts.items():
        print(f"  {source}: {count:,} records")
    
    # Summary by brand
    print("\nTop 20 Brands:")
    brand_counts = df['brand'].value_counts().head(20)
    for brand, count in brand_counts.items():
        print(f"  {brand}: {count:,} records")
    
    # Records with WiFi info
    wifi_count = df[df['wifi_raw'] != ''].shape[0]
    print(f"\nRecords with WiFi information: {wifi_count:,} ({wifi_count/len(df)*100:.1f}%)")
    
    # Category breakdown
    if 'category' in df.columns:
        print("\nRecords by Category:")
        category_counts = df['category'].value_counts().head(10)
        for cat, count in category_counts.items():
            print(f"  {cat}: {count:,} records")
    
    print("\n" + "=" * 80)
    print("Sample Data Table (First 50 Records)")
    print("=" * 80)
    
    # Display key columns
    display_cols = ['source', 'brand', 'model', 'category', 'wifi_raw']
    available_cols = [col for col in display_cols if col in df.columns]
    
    # Truncate long text for display
    display_df = df[available_cols].copy()
    if 'wifi_raw' in display_df.columns:
        display_df['wifi_raw'] = display_df['wifi_raw'].apply(
            lambda x: str(x)[:100] + '...' if len(str(x)) > 100 else str(x)
        )
    if 'model' in display_df.columns:
        display_df['model'] = display_df['model'].apply(
            lambda x: str(x)[:50] + '...' if len(str(x)) > 50 else str(x)
        )
    
    # Set pandas display options
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    pd.set_option('display.max_colwidth', 100)
    pd.set_option('display.max_rows', 50)
    
    print("\n")
    print(display_df.head(50).to_string(index=False))
    
    print("\n" + "=" * 80)
    print(f"Total Records: {len(df):,}")
    print("=" * 80)
    
    return df


def save_to_csv(df, filename='all_raw_data.csv'):
    """
    Save the combined dataframe to CSV.
    """
    if df.empty:
        print("\n[WARNING] No data to save")
        return
    
    # Clean up data for CSV (remove raw_data column if too large)
    save_df = df.copy()
    if 'raw_data' in save_df.columns:
        save_df = save_df.drop('raw_data', axis=1)
    
    save_df.to_csv(filename, index=False, encoding='utf-8')
    print(f"\n[OK] Saved all raw data to: {filename}")
    print(f"     File size: {os.path.getsize(filename):,} bytes")


def main():
    """
    Main function to load and display all raw data.
    """
    # Load all data
    df = load_all_raw_data()
    
    if df.empty:
        print("\n[ERROR] No data found. Run scrapers first.")
        return
    
    # Display table
    df = display_dataframe_table(df)
    
    # Save to CSV
    save_to_csv(df, 'all_raw_data.csv')
    
    print("\n[OK] Complete! Use 'all_raw_data.csv' for further analysis")


if __name__ == "__main__":
    main()

