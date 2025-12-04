"""
Scrape WiFi specifications from GSMArena phone database.
Uses existing GitHub datasets as primary source for efficiency.
"""
import requests
import pandas as pd
import time
import os


def scrape_gsmarena_phones():
    """
    Scrape GSMArena phone database for WiFi specifications.
    Tries GitHub dataset first, falls back to direct scraping if needed.
    """
    wifi_data = []
    
    # Try using existing GitHub dataset first (more efficient)
    github_urls = [
        "https://raw.githubusercontent.com/gsmarena-dataset/gsmarena/main/GSMArena.csv",
        "https://raw.githubusercontent.com/gsmarena-dataset/gsmarena/master/GSMArena.csv",
        "https://raw.githubusercontent.com/Deepakchawla/Mobile-Phone-Dataset-GSMArena/main/GSMArena.csv"
    ]
    
    df = None
    for url in github_urls:
        try:
            print(f"Attempting to fetch from: {url}")
            df = pd.read_csv(url, encoding='utf-8', on_bad_lines='skip')
            print(f"Successfully loaded {len(df)} devices from GitHub dataset")
            break
        except Exception as e:
            print(f"Failed to fetch from {url}: {e}")
            continue
    
    # If GitHub dataset fails, try to scrape directly (slower)
    if df is None:
        print("GitHub dataset unavailable, attempting direct scraping...")
        df = _scrape_gsmarena_direct()
    
    if df is None or len(df) == 0:
        print("[WARNING] No data retrieved from GSMArena")
        return
    
    # Extract WiFi-related columns
    wifi_columns = ['Brand', 'Model', 'WLAN', 'Network', 'Technology']
    available_columns = [col for col in wifi_columns if col in df.columns]
    
    for idx, row in df.iterrows():
        wlan = str(row.get('WLAN', '')).strip() if 'WLAN' in row else ''
        
        # Skip if no WiFi data
        if not wlan or wlan.lower() in ['nan', 'none', '']:
            continue
        
        wifi_data.append({
            'brand': str(row.get('Brand', '')).strip(),
            'model': str(row.get('Model', '')).strip(),
            'wlan_raw': wlan,
            'network': str(row.get('Network', '')).strip() if 'Network' in row else '',
            'technology': str(row.get('Technology', '')).strip() if 'Technology' in row else '',
            'source': 'gsmarena'
        })
        
        # Progress indicator
        if (idx + 1) % 100 == 0:
            print(f"Processed {idx + 1}/{len(df)} devices...")
    
    # Save raw data
    output_df = pd.DataFrame(wifi_data)
    output_df.to_csv('raw_gsmarena.csv', index=False, encoding='utf-8')
    print(f"[OK] GSMArena: {len(output_df)} devices with WiFi specs saved to raw_gsmarena.csv")


def _scrape_gsmarena_direct():
    """
    Fallback: Direct scraping from GSMArena (slower, more fragile).
    This is a basic implementation - may need adjustments based on site structure.
    """
    from bs4 import BeautifulSoup
    
    # GSMArena brand listing page
    brands_url = "https://www.gsmarena.com/makers.php3"
    
    try:
        response = requests.get(brands_url, timeout=30, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # This would need more implementation to navigate brand pages
        # For now, return None to use GitHub dataset
        print("Direct scraping not fully implemented - please use GitHub dataset")
        return None
        
    except Exception as e:
        print(f"Direct scraping failed: {e}")
        return None


if __name__ == "__main__":
    scrape_gsmarena_phones()

