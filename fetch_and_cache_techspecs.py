"""
Fetch all products from TechSpecs API, cache locally, and create sorted dataframe.
This saves API credits by fetching once and working with cached data.
"""
import requests
import pandas as pd
import json
import os
import re
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

CACHE_FILE = 'techspecs_products_cache.json'
CACHE_CSV = 'techspecs_products_cache.csv'


def fetch_all_products(force_refresh=False):
    """
    Fetch all products from TechSpecs API using GET /products endpoint.
    Attempts to use page_size=5000 to minimize API calls.
    If limit is less than 5000, stops and reports the actual limit.
    Uses cache if available unless force_refresh is True.
    
    Returns: List of all products
    """
    base_url = "https://api.techspecs.io/v5"
    
    # Get credentials
    api_key = os.getenv('TECHSPECS_API_KEY')
    api_id = os.getenv('TECHSPECS_API_ID')
    
    if not api_key or not api_id:
        print("[ERROR] TechSpecs API credentials not found in .env file")
        return []
    
    headers = {
        "accept": "application/json",
        "Accept-Encoding": "gzip, deflate",
        "X-API-KEY": api_key,
        "X-API-ID": api_id
    }
    
    # Check cache first - if data exists, don't fetch
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cached_data = json.load(f)
                if cached_data and len(cached_data) > 0:
                    if force_refresh:
                        print(f"[INFO] Cache exists with {len(cached_data)} products, but force_refresh=True")
                        print("[INFO] Will fetch fresh data from API")
                    else:
                        print(f"[INFO] Cache exists with {len(cached_data)} products")
                        print(f"[OK] Using cached data. Use --refresh to force re-fetch")
                        return cached_data
                else:
                    print(f"[WARNING] Cache file exists but is empty. Will fetch from API")
        except Exception as e:
            print(f"[WARNING] Error loading cache: {e}")
            print("[INFO] Will fetch fresh data from API")
    
    print("[INFO] Fetching all products from TechSpecs API using GET /products...")
    print("[WARNING] This will use API credits. Make sure you have enough credits.")
    
    all_products = []
    page = 0
    page_size = 5000  # Try maximum page size (will auto-adjust if too high)
    total_fetched = 0
    
    print(f"[INFO] Attempting to fetch with page_size={page_size}...")
    print(f"[INFO] Will automatically adjust if limit is lower")
    
    while True:
        try:
            # Use GET /products endpoint directly
            products_url = f"{base_url}/products"
            params = {
                "page": page,
                "size": page_size,
                "lang": "en"
            }
            
            response = requests.get(products_url, headers=headers, params=params, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                
                # Parse products from response
                if isinstance(data, dict):
                    if 'data' in data:
                        if isinstance(data['data'], list):
                            products = data['data']
                        elif isinstance(data['data'], dict):
                            products = data['data'].get('products', [])
                        else:
                            products = []
                    else:
                        products = data.get('products', [])
                elif isinstance(data, list):
                    products = data
                else:
                    products = []
                
                if not products:
                    print(f"  [INFO] No products returned on page {page + 1}. Reached end.")
                    break
                
                all_products.extend(products)
                total_fetched += len(products)
                print(f"  Page {page + 1}: Fetched {len(products)} products (Total: {total_fetched})")
                
                # Check if we got fewer products than requested (last page or limit hit)
                if len(products) < page_size:
                    print(f"  [INFO] Received {len(products)} products, less than requested {page_size}")
                    print(f"  [INFO] This indicates either:")
                    print(f"    - Last page reached (all products fetched)")
                    print(f"    - API limit is {len(products)} per page")
                    
                    if len(products) < page_size:
                        print(f"\n[WARNING] API limit appears to be {len(products)} per page (not {page_size})")
                        print(f"[INFO] Stopping and reevaluating...")
                        print(f"[INFO] Total products fetched: {total_fetched}")
                        break
                
                page += 1
                
            elif response.status_code == 400:
                # Bad request - might be page size too large
                error_data = {}
                error_msg = 'Bad Request'
                limit_found = False
                limit_value = None
                
                try:
                    if response.text:
                        error_data = response.json()
                        error_msg = error_data.get('error', {}).get('message', 'Bad Request')
                        
                        # Check errors array for limit information
                        errors = error_data.get('error', {}).get('errors', [])
                        for err in errors:
                            err_msg = str(err.get('message', '')).lower()
                            # Look for patterns like "must be less than or equal to 50"
                            limit_patterns = [
                                r'less.*?than.*?or.*?equal.*?to.*?(\d+)',
                                r'must.*?be.*?less.*?than.*?(\d+)',
                                r'cannot.*?exceed.*?(\d+)',
                                r'maximum.*?is.*?(\d+)',
                                r'max.*?(\d+)',
                                r'limit.*?is.*?(\d+)',
                            ]
                            
                            for pattern in limit_patterns:
                                match = re.search(pattern, err_msg)
                                if match:
                                    try:
                                        limit_value = int(match.group(1))
                                        limit_found = True
                                        print(f"  [INFO] Found limit in error details: {limit_value}")
                                        break
                                    except:
                                        continue
                            
                            if limit_found:
                                break
                        
                        # Also check main error message as fallback
                        if not limit_found:
                            error_lower = str(error_msg).lower()
                            limit_patterns = [
                                r'max.*?(\d+)',
                                r'limit.*?(\d+)',
                                r'maximum.*?(\d+)',
                                r'cannot.*?exceed.*?(\d+)',
                                r'must.*?be.*?less.*?than.*?(\d+)',
                                r'(\d+).*?maximum',
                                r'(\d+).*?limit'
                            ]
                            
                            for pattern in limit_patterns:
                                match = re.search(pattern, error_lower)
                                if match:
                                    try:
                                        limit_value = int(match.group(1))
                                        limit_found = True
                                        print(f"  [INFO] Found limit in error message: {limit_value}")
                                        break
                                    except:
                                        continue
                except:
                    error_msg = response.text[:200] if response.text else 'Bad Request'
                
                print(f"  [ERROR] Bad Request (400): {error_msg}")
                
                if limit_found and limit_value:
                    # Check if limit is less than 5000
                    if limit_value < 5000:
                        print(f"\n[WARNING] API limit ({limit_value}) is less than 5000 per page.")
                        print(f"[INFO] Stopping - will not fetch with smaller page size.")
                        print(f"[INFO] Use cached data or wait for API to support larger page sizes.")
                        all_products = []  # Don't fetch anything
                        break
                    else:
                        # Limit is >= 5000, use it
                        page_size = limit_value
                        print(f"  [INFO] Using limit from error: {page_size}")
                        page = 0  # Reset to first page
                        all_products = []  # Clear previous results
                        total_fetched = 0
                        continue
                else:
                    # No limit found in error message
                    print(f"\n[WARNING] Could not determine API limit from error message.")
                    print(f"[INFO] Since 5000 failed and limit is unknown, stopping.")
                    print(f"[INFO] Will not fetch with smaller page sizes.")
                    all_products = []  # Don't fetch anything
                    break
                    
            elif response.status_code == 402:
                print(f"\n[ERROR] API credits exhausted. Fetched {total_fetched} products.")
                break
            else:
                print(f"  [ERROR] Request failed with status {response.status_code}")
                print(f"  Response: {response.text[:200]}")
                break
                
        except Exception as e:
            print(f"  [ERROR] Error on page {page + 1}: {e}")
            break
    
    print(f"\n[OK] Fetched {len(all_products)} products from API")
    
    # Save to cache
    if all_products:
        print(f"[INFO] Saving {len(all_products)} products to cache: {CACHE_FILE}")
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(all_products, f, indent=2, default=str, ensure_ascii=False)
        print("[OK] Cache saved successfully")
    
    return all_products


def create_dataframe(products):
    """
    Create a sorted dataframe from products.
    Sorted by brand, then by release date.
    """
    if not products:
        print("[WARNING] No products to process")
        return pd.DataFrame()
    
    print(f"\n[INFO] Creating dataframe from {len(products)} products...")
    
    # Extract key information from each product
    df_data = []
    
    for product in products:
        # Extract from nested Product object
        product_obj = product.get('Product', {}) if isinstance(product.get('Product'), dict) else {}
        
        # Get basic info
        product_id = (product.get('_id') or product.get('id') or 
                     product_obj.get('_id') or product_obj.get('id'))
        brand = product_obj.get('Brand', '') or product.get('brand', '') or product.get('Brand', '')
        model = product_obj.get('Model', '') or product.get('model', '') or product.get('Model', '') or product.get('name', '')
        category = product_obj.get('Category', '') or product.get('category', '') or product.get('Category', '')
        release_date = product.get('Release Date', '') or product.get('release_date', '') or product.get('ReleaseDate', '')
        
        # Extract WiFi information
        wifi_info = extract_wifi_from_product(product)
        
        df_data.append({
            'product_id': product_id,
            'brand': str(brand).strip(),
            'model': str(model).strip(),
            'category': str(category).strip(),
            'release_date': release_date,
            'wifi_raw': wifi_info.get('wifi_raw', ''),
            'wifi_fields': ', '.join(wifi_info.get('wifi_fields', [])),
            'full_product': json.dumps(product, default=str)  # Keep full data for reference
        })
    
    # Create dataframe
    df = pd.DataFrame(df_data)
    
    # Clean and sort
    # Convert release_date to datetime for sorting
    df['release_date_parsed'] = pd.to_datetime(df['release_date'], errors='coerce')
    
    # Sort by brand, then by release date (newest first)
    df = df.sort_values(['brand', 'release_date_parsed'], ascending=[True, False], na_position='last')
    
    # Reset index
    df = df.reset_index(drop=True)
    
    # Drop the temporary parsing column
    df = df.drop('release_date_parsed', axis=1)
    
    print(f"[OK] Dataframe created with {len(df)} rows and {len(df.columns)} columns")
    
    return df


def extract_wifi_from_product(product):
    """
    Extract WiFi information from product data.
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
                if value:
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


def main():
    """
    Main function to fetch, cache, and create dataframe.
    """
    print("=" * 80)
    print("TechSpecs Product Fetcher & Cache Manager")
    print("=" * 80)
    
    # Check if cache exists
    cache_exists = os.path.exists(CACHE_FILE)
    
    # Check command line arguments
    import sys
    force_refresh = '--refresh' in sys.argv or '-r' in sys.argv
    
    if cache_exists and not force_refresh:
        print(f"\n[INFO] Cache file found: {CACHE_FILE}")
        print("[INFO] Using cached data. Use --refresh to force re-fetch from API.")
    elif force_refresh:
        print(f"\n[INFO] Force refresh requested. Will fetch from API.")
    
    # Fetch products
    products = fetch_all_products(force_refresh=force_refresh)
    
    if not products:
        print("[ERROR] No products fetched. Check API credentials and credits.")
        return
    
    # Create dataframe
    df = create_dataframe(products)
    
    if df.empty:
        print("[ERROR] Failed to create dataframe")
        return
    
    # Save to CSV with proper quoting to handle commas/newlines
    print(f"\n[INFO] Saving dataframe to: {CACHE_CSV}")
    df.to_csv(CACHE_CSV, index=False, encoding='utf-8', quoting=1, escapechar='\\')  # QUOTE_ALL
    print("[OK] CSV saved successfully")
    
    # Display summary
    print("\n" + "=" * 80)
    print("Summary")
    print("=" * 80)
    print(f"Total products: {len(df)}")
    print(f"\nProducts by brand:")
    brand_counts = df['brand'].value_counts()
    for brand, count in brand_counts.head(20).items():
        print(f"  {brand}: {count}")
    
    print(f"\nProducts with WiFi info: {df[df['wifi_raw'] != ''].shape[0]}")
    print(f"\nProducts by category:")
    if 'category' in df.columns:
        category_counts = df['category'].value_counts()
        for cat, count in category_counts.head(10).items():
            print(f"  {cat}: {count}")
    
    print(f"\n[OK] Dataframe ready! File: {CACHE_CSV}")
    print(f"     Cache file: {CACHE_FILE}")
    
    return df


if __name__ == "__main__":
    df = main()

