"""
Scrape WiFi specifications from PhoneScoop (US-centric phone finder).
PhoneScoop provides detailed US carrier information and WiFi specs.
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re


def scrape_phonescoop():
    """
    Scrape PhoneScoop phone finder for US devices with WiFi specifications.
    PhoneScoop is US-centric and includes carrier details.
    """
    base_url = "https://www.phonescoop.com/phones/finder.php"
    
    # PhoneScoop finder with WiFi filter
    params = {
        'w': 'w',  # WiFi filter
        'f': 'a',  # All phones
        's': 'date'  # Sort by date
    }
    
    phones = []
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        print("Fetching PhoneScoop phone finder page...")
        response = requests.get(base_url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find phone links - PhoneScoop structure may vary
        phone_links = []
        
        # Try multiple selectors for phone links
        selectors = [
            'a[href*="/phones/phone.php"]',
            '.phone a',
            'a.phone-link',
            'table.phone-list a'
        ]
        
        for selector in selectors:
            links = soup.select(selector)
            if links:
                phone_links = links
                print(f"Found {len(links)} phone links using selector: {selector}")
                break
        
        if not phone_links:
            # Fallback: look for any links containing phone model numbers
            all_links = soup.find_all('a', href=True)
            phone_links = [link for link in all_links if '/phones/phone.php' in link.get('href', '')]
            print(f"Found {len(phone_links)} phone links via fallback method")
        
        print(f"Processing {min(len(phone_links), 100)} phones (limited for demo)...")
        
        for i, link in enumerate(phone_links[:100]):  # Limit for initial run
            try:
                href = link.get('href', '')
                if not href.startswith('http'):
                    href = f"https://www.phonescoop.com{href}"
                
                # Extract model name
                model_name = link.get_text().strip()
                if not model_name:
                    continue
                
                # Fetch individual phone page
                phone_response = requests.get(href, headers=headers, timeout=15)
                phone_soup = BeautifulSoup(phone_response.text, 'html.parser')
                
                # Extract WiFi specification
                wifi_spec = _extract_wifi_from_phonescoop(phone_soup)
                
                if wifi_spec:
                    phones.append({
                        'brand': _extract_brand(model_name),
                        'model': model_name,
                        'wlan_raw': wifi_spec,
                        'source': 'phonescoop',
                        'us_carrier': True,
                        'phone_url': href
                    })
                
                # Progress indicator
                if (i + 1) % 10 == 0:
                    print(f"  Processed {i + 1}/{min(len(phone_links), 100)} phones...")
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"  Error processing {href}: {e}")
                continue
        
        # Save raw data
        if phones:
            df = pd.DataFrame(phones)
            df.to_csv('raw_phonescoop.csv', index=False, encoding='utf-8')
            print(f"[OK] PhoneScoop: {len(df)} devices saved to raw_phonescoop.csv")
        else:
            print("[WARNING] PhoneScoop: No devices found. Site structure may have changed.")
            
    except Exception as e:
        print(f"Error scraping PhoneScoop: {e}")
        # Create empty file to prevent pipeline failure
        pd.DataFrame(columns=['brand', 'model', 'wlan_raw', 'source', 'us_carrier']).to_csv(
            'raw_phonescoop.csv', index=False
        )


def _extract_wifi_from_phonescoop(soup):
    """
    Extract WiFi specification from PhoneScoop phone page.
    """
    wifi_patterns = [
        r'Wi-Fi[:\s]+([^\n\r<]+)',
        r'WiFi[:\s]+([^\n\r<]+)',
        r'802\.11[^\n\r<]+',
        r'WLAN[:\s]+([^\n\r<]+)'
    ]
    
    page_text = soup.get_text()
    
    for pattern in wifi_patterns:
        match = re.search(pattern, page_text, re.IGNORECASE)
        if match:
            wifi_text = match.group(1) if match.groups() else match.group(0)
            # Clean up the text
            wifi_text = re.sub(r'\s+', ' ', wifi_text).strip()
            if len(wifi_text) > 5:  # Valid WiFi spec
                return wifi_text
    
    # Try finding in spec tables
    spec_tables = soup.find_all(['table', 'div'], class_=re.compile(r'spec|tech|connect', re.I))
    for table in spec_tables:
        text = table.get_text()
        for pattern in wifi_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                wifi_text = match.group(1) if match.groups() else match.group(0)
                wifi_text = re.sub(r'\s+', ' ', wifi_text).strip()
                if len(wifi_text) > 5:
                    return wifi_text
    
    return None


def _extract_brand(model_name):
    """
    Extract brand name from model name.
    """
    # Common brand prefixes
    brands = ['Apple', 'Samsung', 'Google', 'OnePlus', 'Motorola', 'LG', 
              'Sony', 'Nokia', 'Xiaomi', 'Huawei', 'Oppo', 'Vivo', 'Realme']
    
    model_lower = model_name.lower()
    for brand in brands:
        if model_lower.startswith(brand.lower()):
            return brand
    
    # Default: first word
    return model_name.split()[0] if model_name else 'Unknown'


if __name__ == "__main__":
    scrape_phonescoop()

