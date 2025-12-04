"""
Display techspecs_products_cache.json in a readable table format.
"""
import pandas as pd
import json
import os
import sys

def view_techspecs_cache_table(max_rows=50, filter_brand=None, filter_category=None, filter_model=None):
    """
    Display TechSpecs products cache as a table.
    
    Args:
        max_rows: Maximum number of rows to display
        filter_brand: Filter by brand name (case-insensitive)
        filter_category: Filter by category (e.g., 'Smartphones', 'Tablets')
        filter_model: Filter by model name (case-insensitive)
    """
    json_file = 'techspecs_products_cache.json'
    
    if not os.path.exists(json_file):
        print(f"[ERROR] {json_file} not found.")
        return
    
    print("=" * 100)
    print("TechSpecs Products Cache Table")
    print("=" * 100)
    
    try:
        print(f"\nLoading {json_file}...")
        with open(json_file, 'r', encoding='utf-8') as f:
            products = json.load(f)
        
        print(f"Total products: {len(products)}")
        
        # Convert to DataFrame
        print("Converting to DataFrame...")
        df = pd.DataFrame(products)
        
        # Apply filters
        if filter_brand:
            df = df[df['Brand'].str.lower().str.contains(filter_brand.lower(), na=False)]
            print(f"Filtered by brand '{filter_brand}': {len(df)} products")
        
        if filter_category:
            df = df[df['Category'].str.lower().str.contains(filter_category.lower(), na=False)]
            print(f"Filtered by category '{filter_category}': {len(df)} products")
        
        if filter_model:
            df = df[df['Model'].str.lower().str.contains(filter_model.lower(), na=False)]
            print(f"Filtered by model '{filter_model}': {len(df)} products")
        
        if len(df) == 0:
            print("\n[WARNING] No products match the filters.")
            return
        
        # Select key columns for display
        display_cols = []
        available_cols = df.columns.tolist()
        
        # Priority columns to show
        priority_cols = [
            'Brand', 'Model', 'Category', 'Version', 'Manufacturer',
            'Country', 'Region', 'SIM Type', 'OEM ID', 'english_id'
        ]
        
        # Add priority columns that exist
        for col in priority_cols:
            if col in available_cols:
                display_cols.append(col)
        
        # Add any other columns (limit to avoid too many)
        other_cols = [col for col in available_cols if col not in priority_cols and col not in ['_id', 'Is Translated']]
        display_cols.extend(other_cols[:5])  # Add up to 5 more columns
        
        df_display = df[display_cols].head(max_rows)
        
        # Truncate long text fields for readability
        for col in df_display.columns:
            if df_display[col].dtype == 'object':
                df_display[col] = df_display[col].apply(
                    lambda x: str(x)[:50] + '...' if pd.notna(x) and len(str(x)) > 50 else x
                )
        
        print(f"\nDisplaying first {min(max_rows, len(df_display))} products:\n")
        print(df_display.to_string(index=False))
        
        # Summary statistics
        print("\n" + "=" * 100)
        print("Summary Statistics")
        print("=" * 100)
        
        if 'Brand' in df.columns:
            print("\nBy Brand (Top 15):")
            brand_counts = df['Brand'].value_counts().head(15)
            for brand, count in brand_counts.items():
                if pd.notna(brand):
                    print(f"  {brand}: {count} products")
        
        if 'Category' in df.columns:
            print("\nBy Category:")
            category_counts = df['Category'].value_counts()
            for category, count in category_counts.items():
                if pd.notna(category):
                    print(f"  {category}: {count} products")
        
        if 'Manufacturer' in df.columns:
            print("\nBy Manufacturer (Top 10):")
            manufacturer_counts = df['Manufacturer'].value_counts().head(10)
            for manufacturer, count in manufacturer_counts.items():
                if pd.notna(manufacturer):
                    print(f"  {manufacturer}: {count} products")
        
        if 'Country' in df.columns:
            print("\nBy Country (Top 10):")
            country_counts = df['Country'].value_counts().head(10)
            for country, count in country_counts.items():
                if pd.notna(country):
                    country_str = str(country)[:50]  # Country field might be long
                    print(f"  {country_str}: {count} products")
        
        if 'Region' in df.columns:
            print("\nBy Region (Top 10):")
            region_counts = df['Region'].value_counts().head(10)
            for region, count in region_counts.items():
                if pd.notna(region):
                    print(f"  {region}: {count} products")
        
        # Show available columns
        print("\n" + "=" * 100)
        print("Available Columns:")
        print("=" * 100)
        for i, col in enumerate(available_cols, 1):
            non_null = df[col].notna().sum()
            print(f"  {i:2d}. {col} ({non_null} non-null values)")
        
    except Exception as e:
        print(f"[ERROR] Error reading {json_file}: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    # Parse command line arguments
    max_rows = 50
    filter_brand = None
    filter_category = None
    filter_model = None
    
    if len(sys.argv) > 1:
        try:
            max_rows = int(sys.argv[1])
        except ValueError:
            pass
    
    if len(sys.argv) > 2:
        filter_brand = sys.argv[2]
    
    if len(sys.argv) > 3:
        filter_category = sys.argv[3]
    
    if len(sys.argv) > 4:
        filter_model = sys.argv[4]
    
    view_techspecs_cache_table(
        max_rows=max_rows,
        filter_brand=filter_brand,
        filter_category=filter_category,
        filter_model=filter_model
    )

