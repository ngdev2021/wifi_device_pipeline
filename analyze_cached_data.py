"""
Analyze what information is actually available in the TechSpecs cache.
"""
import json
import pandas as pd
from collections import Counter

def analyze_cached_data():
    """
    Detailed analysis of what's in the TechSpecs cache.
    """
    print("=" * 100)
    print("TechSpecs Cache - Available Information Analysis")
    print("=" * 100)
    
    cache_file = 'techspecs_products_cache.json'
    
    if not os.path.exists(cache_file):
        print(f"[ERROR] {cache_file} not found")
        return
    
    print(f"\nLoading {cache_file}...")
    with open(cache_file, 'r', encoding='utf-8') as f:
        products = json.load(f)
    
    print(f"Total products: {len(products)}")
    
    # Analyze structure
    print("\n" + "=" * 100)
    print("1. DATA STRUCTURE")
    print("=" * 100)
    
    # Get all unique keys across all products
    all_keys = set()
    for product in products:
        all_keys.update(product.keys())
    
    print(f"\nTotal unique fields: {len(all_keys)}")
    print("\nAll available fields:")
    for i, key in enumerate(sorted(all_keys), 1):
        print(f"  {i:2d}. {key}")
    
    # Analyze each field
    print("\n" + "=" * 100)
    print("2. FIELD ANALYSIS")
    print("=" * 100)
    
    field_stats = {}
    for key in sorted(all_keys):
        non_null_count = sum(1 for p in products if key in p and p[key] is not None and p[key] != '')
        null_count = len(products) - non_null_count
        percentage = (non_null_count / len(products)) * 100
        
        # Get sample values
        sample_values = []
        for p in products[:100]:
            if key in p and p[key] is not None and p[key] != '':
                val = str(p[key])
                if len(val) > 50:
                    val = val[:50] + '...'
                if val not in sample_values:
                    sample_values.append(val)
                    if len(sample_values) >= 3:
                        break
        
        field_stats[key] = {
            'non_null': non_null_count,
            'null': null_count,
            'percentage': percentage,
            'samples': sample_values[:3]
        }
    
    # Display field statistics
    for key, stats in field_stats.items():
        print(f"\n{key}:")
        print(f"  Non-null: {stats['non_null']:,} ({stats['percentage']:.1f}%)")
        print(f"  Null/Empty: {stats['null']:,} ({100-stats['percentage']:.1f}%)")
        if stats['samples']:
            print(f"  Sample values:")
            for sample in stats['samples']:
                print(f"    - {sample}")
    
    # Analyze specific important fields
    print("\n" + "=" * 100)
    print("3. DETAILED FIELD BREAKDOWN")
    print("=" * 100)
    
    # Brand analysis
    if 'Brand' in all_keys:
        print("\nBrand Distribution (Top 20):")
        brands = [p.get('Brand', '') for p in products if p.get('Brand')]
        brand_counts = Counter(brands)
        for brand, count in brand_counts.most_common(20):
            print(f"  {brand}: {count:,} products")
    
    # Category analysis
    if 'Category' in all_keys:
        print("\nCategory Distribution:")
        categories = [p.get('Category', '') for p in products if p.get('Category')]
        category_counts = Counter(categories)
        for category, count in category_counts.most_common():
            print(f"  {category}: {count:,} products")
    
    # Manufacturer analysis
    if 'Manufacturer' in all_keys:
        print("\nManufacturer Distribution (Top 15):")
        manufacturers = [p.get('Manufacturer', '') for p in products if p.get('Manufacturer')]
        manufacturer_counts = Counter(manufacturers)
        for manufacturer, count in manufacturer_counts.most_common(15):
            print(f"  {manufacturer}: {count:,} products")
    
    # Country analysis
    if 'Country' in all_keys:
        print("\nCountry Distribution (Top 15):")
        countries = [p.get('Country', '') for p in products if p.get('Country')]
        # Countries might be comma-separated lists
        all_countries = []
        for country_str in countries:
            if country_str:
                # Split by comma and clean
                country_list = [c.strip() for c in str(country_str).split(',')]
                all_countries.extend(country_list[:5])  # Limit to first 5 per product
        
        country_counts = Counter(all_countries)
        for country, count in country_counts.most_common(15):
            print(f"  {country}: {count:,} products")
    
    # Region analysis
    if 'Region' in all_keys:
        print("\nRegion Distribution (Top 15):")
        regions = [p.get('Region', '') for p in products if p.get('Region')]
        region_counts = Counter(regions)
        for region, count in region_counts.most_common(15):
            region_str = str(region)[:60]  # Truncate long region names
            print(f"  {region_str}: {count:,} products")
    
    # SIM Type analysis
    if 'SIM Type' in all_keys:
        print("\nSIM Type Distribution:")
        sim_types = [p.get('SIM Type', '') for p in products if p.get('SIM Type')]
        sim_counts = Counter(sim_types)
        for sim_type, count in sim_counts.most_common():
            print(f"  {sim_type}: {count:,} products")
    
    # Show sample products
    print("\n" + "=" * 100)
    print("4. SAMPLE PRODUCTS")
    print("=" * 100)
    
    for i, product in enumerate(products[:5], 1):
        print(f"\nSample Product {i}:")
        print(f"  Brand: {product.get('Brand', 'N/A')}")
        print(f"  Model: {product.get('Model', 'N/A')}")
        print(f"  Category: {product.get('Category', 'N/A')}")
        print(f"  Version: {product.get('Version', 'N/A')}")
        print(f"  Manufacturer: {product.get('Manufacturer', 'N/A')}")
        print(f"  OEM ID: {product.get('OEM ID', 'N/A')}")
        print(f"  Product ID: {product.get('_id', 'N/A')}")
        print(f"  English ID: {product.get('english_id', 'N/A')}")
    
    # Summary
    print("\n" + "=" * 100)
    print("5. SUMMARY")
    print("=" * 100)
    
    print("\nWhat IS available:")
    print("  - Product identification (Brand, Model, Version, OEM ID)")
    print("  - Product classification (Category)")
    print("  - Manufacturing info (Manufacturer)")
    print("  - Geographic distribution (Country, Region)")
    print("  - SIM card type (for mobile devices)")
    print("  - Product IDs for API lookups (_id, english_id)")
    
    print("\nWhat is NOT available:")
    print("  - WiFi/WLAN specifications")
    print("  - Technical specifications (Inside, Design sections)")
    print("  - Connectivity details")
    print("  - Hardware components")
    print("  - Performance metrics")
    
    print("\nUse cases for this data:")
    print("  - Device identification and lookup")
    print("  - Brand/model filtering")
    print("  - Geographic market analysis")
    print("  - Product catalog management")
    print("  - As a starting point for detailed API queries (using _id)")
    
    print("\nTo get WiFi specs:")
    print("  - Use the _id or english_id to call GET /products/:id endpoint")
    print("  - This returns full product details including WiFi specifications")
    print("  - Cost: 1 API credit per product detail call")


if __name__ == '__main__':
    import os
    analyze_cached_data()

