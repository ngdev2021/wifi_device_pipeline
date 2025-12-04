"""
Main orchestrator script for WiFi device pipeline.
Runs all scrapers and normalization in sequence.
"""
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import scraper modules
try:
    from scrape_gsmarena import scrape_gsmarena_phones
except ImportError as e:
    print(f"Warning: Could not import scrape_gsmarena: {e}")

try:
    from scrape_phonescoop import scrape_phonescoop
except ImportError as e:
    print(f"Warning: Could not import scrape_phonescoop: {e}")

try:
    from parse_apple_wifi import parse_apple_wifi_table
except ImportError as e:
    print(f"Warning: Could not import parse_apple_wifi: {e}")

try:
    from scrape_samsung import scrape_samsung_us
except ImportError as e:
    print(f"Warning: Could not import scrape_samsung: {e}")

try:
    from scrape_techspecs import scrape_techspecs
except ImportError as e:
    print(f"Warning: Could not import scrape_techspecs: {e}")

try:
    from normalize_and_upsert import upsert_master
except ImportError as e:
    print(f"Warning: Could not import normalize_and_upsert: {e}")


def main():
    """
    Run the complete WiFi device pipeline.
    """
    print("=" * 60)
    print("WiFi Device Pipeline - Comprehensive WiFi Specs Database")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    steps = [
        ("Scraping GSMArena", scrape_gsmarena_phones),
        ("Scraping PhoneScoop (US)", scrape_phonescoop),
        ("Parsing Apple WiFi table", parse_apple_wifi_table),
        ("Scraping Samsung US", scrape_samsung_us),
        ("Scraping TechSpecs API", lambda: scrape_techspecs(max_products=50) if 'scrape_techspecs' in globals() else None),
        ("Normalizing & upserting", upsert_master)
    ]
    
    for step_name, step_func in steps:
        print(f"\n{'=' * 60}")
        print(f"Step: {step_name}")
        print(f"{'=' * 60}")
        
        try:
            step_func()
            print(f"[OK] {step_name} completed successfully")
        except Exception as e:
            print(f"[ERROR] {step_name} failed: {e}")
            print("  Continuing with next step...")
            continue
    
    print(f"\n{'=' * 60}")
    print("Pipeline Complete!")
    print(f"Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'=' * 60}")
    
    # Check output files
    output_files = [
        'raw_gsmarena.csv',
        'raw_phonescoop.csv',
        'raw_apple_wifi.csv',
        'raw_samsung.csv',
        'master_wifi_devices.csv'
    ]
    
    print("\nOutput files:")
    for file in output_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"  [OK] {file} ({size:,} bytes)")
        else:
            print(f"  [MISSING] {file} (not found)")
    
    print("\nNext steps:")
    print("  1. Review master_wifi_devices.csv for troubleshooting")
    print("  2. Schedule daily runs via cron/task scheduler")
    print("  3. Add custom devices or corrections as needed")


if __name__ == "__main__":
    main()

