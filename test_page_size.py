"""Test different page sizes to find the maximum allowed."""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

headers = {
    'accept': 'application/json',
    'X-API-KEY': os.getenv('TECHSPECS_API_KEY'),
    'X-API-ID': os.getenv('TECHSPECS_API_ID')
}

# Test sizes in increments
test_sizes = [10, 50, 100, 200, 500, 1000, 2000, 5000]

print("Testing page sizes to find maximum...")
print("=" * 60)

for size in test_sizes:
    try:
        response = requests.get(
            'https://api.techspecs.io/v5/products',
            headers=headers,
            params={'page': 0, 'size': size},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            total = data.get('total_results', 0)
            per_page = data.get('total_results_per_page', 0)
            products = len(data.get('data', []))
            print(f"Size {size:5d}: OK - Got {products} products (per_page={per_page}, total={total})")
        else:
            error_msg = response.text[:100] if response.text else 'No error message'
            print(f"Size {size:5d}: FAIL ({response.status_code}) - {error_msg}")
            if response.status_code == 400:
                # Try to parse error for limit info
                try:
                    error_data = response.json()
                    print(f"         Error details: {error_data}")
                except:
                    pass
            break  # Stop testing if we hit an error
    except Exception as e:
        print(f"Size {size:5d}: ERROR - {e}")
        break

print("=" * 60)

