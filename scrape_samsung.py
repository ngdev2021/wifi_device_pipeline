"""
Scrape Samsung US Galaxy device WiFi specifications from official specs pages.
Samsung US site provides detailed WiFi specs for Galaxy devices.
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re


def scrape_samsung_us():
    """
    Scrape Samsung US Galaxy phones from official specs pages.
    Covers S-series, Z-series (Fold/Flip), A-series, and Note series.
    """
    # Samsung US Galaxy lineup pages
    base_urls = [
        "https://www.samsung.com/us/smartphones/galaxy-s/",      # S-series
        "https://www.samsung.com/us/smartphones/galaxy-z/",      # Fold/Flip
        "https://www.samsung.com/us/smartphones/galaxy-a/",      # A-series
        "https://www.samsung.com/us/smartphones/galaxy-note/",   # Note series
        "https://www.samsung.com/us/tablets/galaxy-tab/"         # Tablets
    ]
    
    samsung_data = []
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    print("Scraping Samsung US device specifications...")
    
    for base_url in base_urls:
        try:
            print(f"  Fetching: {base_url}")
            response = requests.get(base_url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all phone/device model links
            # Samsung site structure: links to individual device pages
            model_links = []
            
            # Try multiple selectors for device links
            selectors = [
                'a[href*="/smartphones/galaxy"]',
                'a[href*="/tablets/galaxy"]',
                'a[href*="/specs"]',
                '.product-link',
                '.device-link'
            ]
            
            for selector in selectors:
                links = soup.select(selector)
                if links:
                    model_links = links
                    break
            
            # Fallback: find links containing model numbers
            if not model_links:
                all_links = soup.find_all('a', href=True)
                model_links = [
                    link for link in all_links 
                    if any(x in link.get('href', '').lower() for x in ['galaxy', 'specs', 's25', 's24', 'z-fold', 'z-flip'])
                ]
            
            print(f"    Found {len(model_links)} potential device links")
            
            # Limit devices per category to avoid excessive requests
            for link in model_links[:15]:
                try:
                    href = link.get('href', '')
                    if not href.startswith('http'):
                        href = f"https://www.samsung.com{href}"
                    
                    # Skip if not a specs page
                    if '/specs' not in href and '/smartphones/' not in href and '/tablets/' not in href:
                        continue
                    
                    # Try to get specs page directly
                    if '/specs' not in href:
                        # Try to construct specs URL
                        model_slug = href.split('/')[-2] if href.endswith('/') else href.split('/')[-1]
                        specs_url = f"https://www.samsung.com/us/smartphones/{model_slug}/specs/"
                    else:
                        specs_url = href
                    
                    print(f"    Fetching specs: {specs_url}")
                    model_response = requests.get(specs_url, headers=headers, timeout=15)
                    
                    if model_response.status_code != 200:
                        continue
                    
                    model_soup = BeautifulSoup(model_response.text, 'html.parser')
                    
                    # Extract device name
                    model_name = _extract_samsung_model_name(model_soup, link)
                    
                    # Extract WiFi specifications
                    wifi_specs = _extract_samsung_wifi(model_soup)
                    
                    if wifi_specs or model_name:
                        samsung_data.append({
                            'brand': 'Samsung',
                            'model': model_name,
                            'wlan_raw': wifi_specs,
                            'source': 'samsung_us_official',
                            'us_carrier': True,
                            'model_url': specs_url
                        })
                        print(f"      [OK] {model_name}: {wifi_specs[:50] if wifi_specs else 'No WiFi spec'}")
                    
                    time.sleep(1)  # Rate limiting
                    
                except Exception as e:
                    print(f"      [ERROR] Error processing {href}: {e}")
                    continue
            
            time.sleep(2)  # Delay between categories
            
        except Exception as e:
            print(f"  [ERROR] Error scraping {base_url}: {e}")
            continue
    
    # Save raw data
    if samsung_data:
        df = pd.DataFrame(samsung_data)
        df.to_csv('raw_samsung.csv', index=False, encoding='utf-8')
        print(f"\n[OK] Samsung: {len(df)} devices saved to raw_samsung.csv")
    else:
        print("\n[WARNING] Samsung: No devices found. Site structure may have changed.")
        # Create empty file
        pd.DataFrame(columns=['brand', 'model', 'wlan_raw', 'source', 'us_carrier']).to_csv(
            'raw_samsung.csv', index=False
        )


def _extract_samsung_model_name(soup, link):
    """
    Extract Samsung device model name from page.
    """
    # Try multiple methods
    selectors = [
        'h1',
        '.product-title',
        '.device-name',
        'title'
    ]
    
    for selector in selectors:
        element = soup.select_one(selector)
        if element:
            text = element.get_text().strip()
            if text and 'Galaxy' in text:
                return text.split('|')[0].strip()  # Remove site name if present
    
    # Fallback: use link text
    link_text = link.get_text().strip()
    if link_text:
        return link_text
    
    return 'Samsung Galaxy Device'


def _extract_samsung_wifi(soup):
    """
    Extract WiFi specifications from Samsung specs page.
    """
    wifi_patterns = [
        r'Wi-Fi[:\s]+([^\n\r<]+)',
        r'WiFi[:\s]+([^\n\r<]+)',
        r'802\.11[^\n\r<]+',
        r'WLAN[:\s]+([^\n\r<]+)',
        r'Wi-Fi\s+6E?[^\n\r<]*',
        r'Wi-Fi\s+7[^\n\r<]*'
    ]
    
    # Search in page text
    page_text = soup.get_text()
    
    for pattern in wifi_patterns:
        matches = re.finditer(pattern, page_text, re.IGNORECASE)
        for match in matches:
            wifi_text = match.group(1) if match.groups() else match.group(0)
            wifi_text = re.sub(r'\s+', ' ', wifi_text).strip()
            
            # Validate: should contain WiFi-related terms
            if any(term in wifi_text.lower() for term in ['802.11', 'wifi', 'wi-fi', 'wlan', '6e', '6ghz']):
                if len(wifi_text) > 5:
                    return wifi_text
    
    # Try finding in spec tables/sections
    spec_sections = soup.find_all(['div', 'section', 'table'], 
                                  class_=re.compile(r'spec|network|connect|wifi', re.I))
    
    for section in spec_sections:
        text = section.get_text()
        for pattern in wifi_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                wifi_text = match.group(1) if match.groups() else match.group(0)
                wifi_text = re.sub(r'\s+', ' ', wifi_text).strip()
                if len(wifi_text) > 5:
                    return wifi_text
    
    # Try finding specific WiFi elements
    wifi_elements = soup.find_all(string=re.compile(r'Wi-Fi|WiFi|802\.11', re.I))
    for elem in wifi_elements:
        parent = elem.parent
        if parent:
            text = parent.get_text()
            wifi_match = re.search(r'(Wi-Fi|WiFi|802\.11[^\n\r<]+)', text, re.I)
            if wifi_match:
                return wifi_match.group(1).strip()
    
    return None


if __name__ == "__main__":
    scrape_samsung_us()

