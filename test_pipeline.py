"""
Quick test script to verify pipeline components work.
Tests individual modules without full scraping.
"""
import os
import pandas as pd


def test_normalize():
    """Test the normalization function with sample data."""
    from normalize_and_upsert import normalize_wifi
    
    test_cases = [
        {
            'brand': 'Apple',
            'model': 'iPhone 15 Pro',
            'wlan_raw': 'Wi-Fi 6E (802.11ax), dual-band, 2x2 MIMO',
            'source': 'apple_official'
        },
        {
            'brand': 'Samsung',
            'model': 'Galaxy S25 Ultra',
            'wlan_raw': 'Wi-Fi 7 (802.11be), tri-band, 2x2 MIMO, 6GHz support, 160MHz',
            'source': 'samsung_us_official'
        },
        {
            'brand': 'Google',
            'model': 'Pixel 8',
            'wlan_raw': '802.11 a/b/g/n/ac/ax, dual-band',
            'source': 'phonescoop'
        }
    ]
    
    print("Testing normalization function...")
    for test_case in test_cases:
        result = normalize_wifi(pd.Series(test_case))
        if result:
            print(f"\n[OK] {test_case['model']}:")
            print(f"  WiFi 6E: {result.get('wifi6e', False)}")
            print(f"  WiFi 7: {result.get('wifi7', False)}")
            print(f"  6GHz: {result.get('band_6ghz', False)}")
            print(f"  MIMO: {result.get('mimo_streams', 'unknown')}")
            print(f"  MU-MIMO: {result.get('mu_mimo', 'unknown')}")
            print(f"  Channel Width: {result.get('channel_width', 'unknown')}")
            print(f"  Max PHY: {result.get('max_phy_rate', 'unknown')}")
            print(f"  WiFi Vendor: {result.get('wifi_vendor', 'unknown')}")
            print(f"  WiFi Chipset: {result.get('wifi_chipset', 'unknown')}")
            print(f"  DFS Support: {result.get('dfs_support', 'unknown')}")
        else:
            print(f"[ERROR] {test_case['model']}: Normalization failed")
    
    print("\n[OK] Normalization test complete")


def test_file_structure():
    """Verify all required files exist."""
    required_files = [
        'scrape_gsmarena.py',
        'scrape_phonescoop.py',
        'parse_apple_wifi.py',
        'scrape_samsung.py',
        'normalize_and_upsert.py',
        'run_pipeline.py',
        'requirements.txt',
        'README.md'
    ]
    
    print("Checking file structure...")
    all_present = True
    for file in required_files:
        if os.path.exists(file):
            print(f"  [OK] {file}")
        else:
            print(f"  [MISSING] {file} (missing)")
            all_present = False
    
    if all_present:
        print("\n[OK] All required files present")
    else:
        print("\n[ERROR] Some files are missing")
    
    return all_present


if __name__ == "__main__":
    print("=" * 60)
    print("WiFi Device Pipeline - Test Script")
    print("=" * 60)
    
    test_file_structure()
    print()
    test_normalize()
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)

