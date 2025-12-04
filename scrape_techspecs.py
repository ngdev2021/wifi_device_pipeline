"""
Scrape WiFi specifications from TechSpecs API.
TechSpecs provides structured product specifications including WiFi details.
"""
import requests
import pandas as pd
import time
import json
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def scrape_techspecs(api_key=None, api_id=None, max_products=100, use_cache=True):
    """
    Scrape TechSpecs API for WiFi device specifications.
    
    Args:
        api_key: TechSpecs API key (X-API-KEY header)
        api_id: TechSpecs API ID (X-API-ID header)
        max_products: Maximum number of products to fetch
    
    Note: TechSpecs API requires both X-API-KEY and X-API-ID headers.
    Set environment variables TECHSPECS_API_KEY and TECHSPECS_API_ID, or pass as arguments.
    """
    base_url = "https://api.techspecs.io/v5"
    headers = {
        "accept": "application/json",
        "Accept-Encoding": "gzip, deflate"
    }
    
    # Get credentials from environment if not provided
    if not api_key:
        api_key = os.getenv('TECHSPECS_API_KEY')
    if not api_id:
        api_id = os.getenv('TECHSPECS_API_ID')
    
    # Add API credentials if provided
    if api_key and api_id:
        headers["X-API-KEY"] = api_key
        headers["X-API-ID"] = api_id
        print("[INFO] Using TechSpecs API credentials")
    else:
        print("[WARNING] TechSpecs API credentials not provided.")
        print("  Set TECHSPECS_API_KEY and TECHSPECS_API_ID environment variables")
        print("  or pass api_key and api_id arguments.")
        print("  Creating empty file - API requires authentication.")
        pd.DataFrame(columns=['brand', 'model', 'wlan_raw', 'source']).to_csv(
            'raw_techspecs.csv', index=False
        )
        return
    
    techspecs_data = []
    
    # Check for cached JSON data first (preferred - has full product data)
    cache_json = 'techspecs_products_cache.json'
    if use_cache and os.path.exists(cache_json):
        print(f"[INFO] Loading products from cache: {cache_json}")
        try:
            with open(cache_json, 'r', encoding='utf-8') as f:
                cached_products = json.load(f)
            print(f"[OK] Loaded {len(cached_products)} products from cache")
            
            # Extract WiFi info from cached products
            for product in cached_products:
                # Get basic info
                brand = product.get('Brand', '') or product.get('brand', '')
                model = product.get('Model', '') or product.get('model', '') or product.get('name', '')
                
                # Extract WiFi information
                wifi_info = extract_techspecs_wifi(product)
                wlan_raw = wifi_info.get('wlan_raw', '')
                
                # Include all products, even if no WiFi info (we'll normalize later)
                if brand or model:
                    techspecs_data.append({
                        'brand': str(brand).strip(),
                        'model': str(model).strip(),
                        'wlan_raw': wlan_raw,
                        'source': 'techspecs_api',
                        'product_id': str(product.get('_id', '') or product.get('id', '')),
                    })
            
            if techspecs_data:
                df = pd.DataFrame(techspecs_data)
                df.to_csv('raw_techspecs.csv', index=False, encoding='utf-8')
                wifi_count = df[df['wlan_raw'] != ''].shape[0]
                print(f"[OK] TechSpecs: {len(df)} devices from cache ({wifi_count} with WiFi specs) saved to raw_techspecs.csv")
                return
        except Exception as e:
            print(f"[WARNING] Error loading JSON cache: {e}")
            import traceback
            traceback.print_exc()
            print("[INFO] Will try CSV cache or fetch from API")
    
    # Fallback: Check for cached CSV data
    cache_csv = 'techspecs_products_cache.csv'
    if use_cache and os.path.exists(cache_csv):
        print(f"[INFO] Loading products from CSV cache: {cache_csv}")
        try:
            cached_df = pd.read_csv(cache_csv, encoding='utf-8', quoting=1)
            print(f"[OK] Loaded {len(cached_df)} products from CSV cache")
            
            # Convert cached data to expected format
            for _, row in cached_df.iterrows():
                techspecs_data.append({
                    'brand': str(row.get('brand', '')).strip(),
                    'model': str(row.get('model', '')).strip(),
                    'wlan_raw': str(row.get('wifi_raw', '')).strip() if pd.notna(row.get('wifi_raw')) else '',
                    'source': 'techspecs_api',
                    'product_id': str(row.get('product_id', '')).strip() if pd.notna(row.get('product_id')) else '',
                })
            
            if techspecs_data:
                df = pd.DataFrame(techspecs_data)
                df.to_csv('raw_techspecs.csv', index=False, encoding='utf-8')
                wifi_count = df[df['wlan_raw'] != ''].shape[0]
                print(f"[OK] TechSpecs: {len(df)} devices from CSV cache ({wifi_count} with WiFi specs) saved to raw_techspecs.csv")
                return
        except Exception as e:
            print(f"[WARNING] Error loading CSV cache: {e}")
            print("[INFO] Will fetch from API instead")
    
    try:
        print("Fetching categories from TechSpecs...")
        # Get categories to find smartphones/mobile devices
        categories_url = f"{base_url}/categories?page=0&size=50"
        categories_response = requests.get(categories_url, headers=headers, timeout=30)
        
        if categories_response.status_code == 200:
            categories = categories_response.json()
            print(f"  Found {len(categories.get('data', []))} categories")
        else:
            print(f"  [WARNING] Could not fetch categories: {categories_response.status_code}")
            categories = {'data': []}
        
        # Search for smartphones and mobile devices
        search_queries = [
            "smartphone",
            "mobile phone",
            "tablet",
            "iPhone",
            "Galaxy",
            "Pixel"
        ]
        
        all_product_ids = set()
        
        for query in search_queries:
            try:
                print(f"\nSearching for: {query}")
                search_url = f"{base_url}/products/search"
                params = {
                    "query": query,
                    "keepCasing": "true",
                    "page": 0,
                    "size": 20  # Reduced from 50 to avoid API limits
                }
                
                search_response = requests.get(search_url, headers=headers, params=params, timeout=30)
                
                if search_response.status_code == 200:
                    search_results = search_response.json()
                    # Handle different response structures
                    if isinstance(search_results, list):
                        products = search_results
                    elif isinstance(search_results, dict):
                        products = search_results.get('data', {}).get('products', []) if 'data' in search_results else search_results.get('products', [])
                    else:
                        products = []
                    
                    for product in products:
                        # Extract product ID from nested Product object
                        product_obj = product.get('Product', {}) if isinstance(product.get('Product'), dict) else {}
                        product_id = product.get('_id') or product.get('id') or product_obj.get('_id') or product_obj.get('id')
                        if product_id:
                            all_product_ids.add(product_id)
                    
                    print(f"  Found {len(products)} products")
                else:
                    print(f"  [WARNING] Search failed: {search_response.status_code}")
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"  [ERROR] Error searching for '{query}': {e}")
                continue
        
        print(f"\nTotal unique products found: {len(all_product_ids)}")
        print(f"Fetching product details (limited to {max_products})...")
        
        # Fetch product details
        for idx, product_id in enumerate(list(all_product_ids)[:max_products]):
            try:
                if (idx + 1) % 10 == 0:
                    print(f"  Processed {idx + 1}/{min(len(all_product_ids), max_products)} products...")
                
                product_url = f"{base_url}/products/{product_id}?lang=en"
                product_response = requests.get(product_url, headers=headers, timeout=15)
                
                if product_response.status_code == 200:
                    product_data = product_response.json()
                    
                    # Extract WiFi information
                    wifi_info = extract_techspecs_wifi(product_data)
                    
                    if wifi_info:
                        techspecs_data.append({
                            'brand': wifi_info.get('brand', ''),
                            'model': wifi_info.get('model', ''),
                            'wlan_raw': wifi_info.get('wlan_raw', ''),
                            'source': 'techspecs_api',
                            'product_id': product_id,
                            'product_url': product_url
                        })
                
                time.sleep(0.3)  # Rate limiting
                
            except Exception as e:
                print(f"  [ERROR] Error fetching product {product_id}: {e}")
                continue
        
        # Save raw data
        if techspecs_data:
            df = pd.DataFrame(techspecs_data)
            df.to_csv('raw_techspecs.csv', index=False, encoding='utf-8')
            print(f"\n[OK] TechSpecs: {len(df)} devices saved to raw_techspecs.csv")
        else:
            print("\n[WARNING] TechSpecs: No devices found with WiFi specs")
            # Create empty file
            pd.DataFrame(columns=['brand', 'model', 'wlan_raw', 'source']).to_csv(
                'raw_techspecs.csv', index=False
            )
            
    except Exception as e:
        print(f"[ERROR] Error scraping TechSpecs: {e}")
        import traceback
        traceback.print_exc()
        # Create empty file
        pd.DataFrame(columns=['brand', 'model', 'wlan_raw', 'source']).to_csv(
            'raw_techspecs.csv', index=False
        )


def extract_techspecs_wifi(product_data):
    """
    Extract WiFi specifications from TechSpecs product data.
    Handles both full product detail structure and simplified cache structure.
    """
    wifi_info = {
        'wlan_raw': ''
    }
    
    wifi_specs = []
    wifi_fields_to_check = [
        'wifi', 'wlan', 'wireless', 'wi-fi', 'wi_fi',
        'connectivity', 'network', 'wireless_lan', 'wireless_lan_standards'
    ]
    
    # Method 1: Check 'Inside' section (full product details)
    if 'Inside' in product_data and isinstance(product_data['Inside'], dict):
        inside = product_data['Inside']
        for key, value in inside.items():
            key_lower = str(key).lower()
            if any(field in key_lower for field in wifi_fields_to_check):
                if value:
                    wifi_specs.append(f"{key}: {value}")
    
    # Method 2: Check 'Design' section
    if 'Design' in product_data and isinstance(product_data['Design'], dict):
        design = product_data['Design']
        for key, value in design.items():
            key_lower = str(key).lower()
            if any(field in key_lower for field in wifi_fields_to_check):
                if value:
                    wifi_specs.append(f"{key}: {value}")
    
    # Method 3: Check top-level specifications
    if 'specifications' in product_data and isinstance(product_data['specifications'], dict):
        specs = product_data['specifications']
        for key, value in specs.items():
            key_lower = str(key).lower()
            if any(field in key_lower for field in wifi_fields_to_check):
                if value and not isinstance(value, (dict, list)):
                    wifi_specs.append(f"{key}: {value}")
    
    # Method 4: Check top-level fields
    for key, value in product_data.items():
        if isinstance(key, str):
            key_lower = key.lower()
            if any(field in key_lower for field in wifi_fields_to_check):
                if value and not isinstance(value, (dict, list)):
                    wifi_specs.append(f"{key}: {value}")
    
    # Method 5: Check nested connectivity structures
    if 'connectivity' in product_data:
        connectivity = product_data['connectivity']
        if isinstance(connectivity, dict):
            for key, value in connectivity.items():
                if any(field in str(key).lower() for field in wifi_fields_to_check):
                    if value:
                        wifi_specs.append(str(value))
        elif isinstance(connectivity, list):
            for item in connectivity:
                if isinstance(item, dict):
                    for key, value in item.items():
                        if any(field in str(key).lower() for field in wifi_fields_to_check):
                            if value:
                                wifi_specs.append(str(value))
    
    # Combine all WiFi specs
    if wifi_specs:
        wifi_info['wlan_raw'] = ' | '.join(wifi_specs)
    
    return wifi_info


def test_techspecs_api():
    """
    Test function to check TechSpecs API connectivity and sample data.
    """
    print("Testing TechSpecs API...")
    
    base_url = "https://api.techspecs.io/v5"
    headers = {"accept": "application/json"}
    
    # Get credentials from environment
    api_key = os.getenv('TECHSPECS_API_KEY')
    api_id = os.getenv('TECHSPECS_API_ID')
    
    if api_key and api_id:
        headers["X-API-KEY"] = api_key
        headers["X-API-ID"] = api_id
        print("[INFO] Using API credentials from environment")
    else:
        print("[WARNING] API credentials not found in environment")
        print("  Set TECHSPECS_API_KEY and TECHSPECS_API_ID environment variables")
        print("  Testing without credentials (will likely fail)...")
    
    # Test 1: Search for iPhone
    print("\n1. Testing product search...")
    try:
        search_url = f"{base_url}/products/search"
        params = {
            "query": "iPhone 14",
            "keepCasing": "true",
            "page": 0,
            "size": 10  # Minimum size required by API
        }
        response = requests.get(search_url, headers=headers, params=params, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response type: {type(data)}")
            # Handle different response structures
            if isinstance(data, list):
                products = data
            elif isinstance(data, dict):
                if 'data' in data and isinstance(data['data'], dict):
                    products = data['data'].get('products', [])
                elif 'data' in data and isinstance(data['data'], list):
                    products = data['data']
                else:
                    products = data.get('products', [])
            else:
                products = []
            print(f"   [OK] Found {len(products)} products")
            if len(products) > 0:
                print(f"   Sample product keys: {list(products[0].keys())[:5] if isinstance(products[0], dict) else 'N/A'}")
            
            if products:
                # Try different ID field names
                product = products[0]
                product_obj = product.get('Product', {}) if isinstance(product.get('Product'), dict) else {}
                product_id = product.get('_id') or product.get('id') or product_obj.get('_id') or product_obj.get('id')
                print(f"   Sample product structure: {list(product.keys())}")
                if product_obj:
                    print(f"   Product object keys: {list(product_obj.keys())[:10]}")
                print(f"   Sample product ID: {product_id}")
                # Print full first product for debugging
                import json
                print(f"   Full product (first 500 chars): {json.dumps(product, indent=2, default=str)[:500]}")
                
                # Test 2: Get product details
                print("\n2. Testing product details...")
                product_url = f"{base_url}/products/{product_id}?lang=en"
                product_response = requests.get(product_url, headers=headers, timeout=15)
                
                if product_response.status_code == 200:
                    response_data = product_response.json()
                    # Extract actual product data from response
                    product_data = response_data.get('data', response_data) if isinstance(response_data, dict) else response_data
                    print(f"   [OK] Product data retrieved")
                    
                    # Extract brand/model from nested structure
                    product_obj = product_data.get('Product', {}) if isinstance(product_data.get('Product'), dict) else {}
                    brand = product_obj.get('Brand', '') or product_data.get('brand', 'N/A')
                    model = product_obj.get('Model', '') or product_data.get('name', 'N/A')
                    print(f"   Brand: {brand}")
                    print(f"   Model: {model}")
                    
                    # Check for WiFi fields in various locations
                    wifi_found = False
                    wifi_fields = []
                    
                    # Check specifications
                    if 'specifications' in product_data:
                        specs = product_data['specifications']
                        if isinstance(specs, dict):
                            for key in specs.keys():
                                if 'wifi' in str(key).lower() or 'wlan' in str(key).lower() or 'wireless' in str(key).lower():
                                    wifi_found = True
                                    wifi_fields.append(key)
                    
                    # Check top-level fields
                    for key in product_data.keys():
                        if 'wifi' in str(key).lower() or 'wlan' in str(key).lower() or 'wireless' in str(key).lower():
                            wifi_found = True
                            wifi_fields.append(key)
                    
                    # Check 'Inside' section which likely contains connectivity specs
                    if 'Inside' in product_data and isinstance(product_data['Inside'], dict):
                        inside_keys = list(product_data['Inside'].keys())
                        wifi_inside = [k for k in inside_keys if 'wifi' in str(k).lower() or 'wlan' in str(k).lower() or 'wireless' in str(k).lower()]
                        if wifi_inside:
                            wifi_found = True
                            wifi_fields.extend(wifi_inside)
                            print(f"   [OK] WiFi fields found in 'Inside' section: {', '.join(wifi_inside[:5])}")
                    
                    if wifi_found:
                        print(f"   [OK] Total WiFi fields found: {', '.join(wifi_fields[:5])}")
                    else:
                        print("   [WARNING] No WiFi fields found - checking 'Inside' section...")
                        if 'Inside' in product_data:
                            inside = product_data['Inside']
                            if isinstance(inside, dict):
                                print(f"   'Inside' section keys (first 20): {list(inside.keys())[:20]}")
                else:
                    print(f"   [ERROR] Product details failed: {product_response.status_code}")
        else:
            print(f"   [ERROR] Search failed: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
    
    except Exception as e:
        print(f"   [ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        test_techspecs_api()
    else:
        # Credentials will be loaded from .env file automatically
        scrape_techspecs(max_products=50)

