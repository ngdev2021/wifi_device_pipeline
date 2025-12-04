# WiFi Device Pipeline

A comprehensive pipeline for scraping and normalizing WiFi specifications from multiple sources to create a master database for troubleshooting WiFi issues.

## Overview

This pipeline scrapes WiFi specifications from:
- **GSMArena**: Large phone database with WiFi specs
- **PhoneScoop**: US-centric phone finder with carrier details
- **Apple**: Official WiFi/Ethernet specifications table
- **Samsung**: US official Galaxy device specs
- **TechSpecs API**: Structured product specifications API (requires API credentials)

## Installation

```bash
pip install -r requirements.txt
```

## API Credentials (Optional)

TechSpecs API requires authentication. To use it:

1. Sign up at https://techspecs.io
2. Get your API credentials (API Key and API ID)
3. Create a `.env` file in the project root:
   ```bash
   # Windows PowerShell
   Copy-Item env_template.txt .env
   
   # Linux/Mac
   cp env_template.txt .env
   ```
4. Edit `.env` and add your credentials:
   ```
   TECHSPECS_API_KEY=your_actual_api_key
   TECHSPECS_API_ID=your_actual_api_id
   ```

The pipeline will automatically load credentials from the `.env` file. The `.env` file is git-ignored for security. The pipeline will work without TechSpecs credentials, but will skip that source.

## Usage

### Option 1: Fetch and Cache TechSpecs Products (Recommended)

To save API credits, fetch all products once and cache them:

```bash
python fetch_and_cache_techspecs.py
```

This will:
- Fetch all products from TechSpecs API (uses credits)
- Cache products locally in `techspecs_products_cache.json` and `techspecs_products_cache.csv`
- Create a sorted dataframe (by brand, then release date)
- Future runs will use cached data (no API credits used)

### Option 2: Run Complete Pipeline

Run the complete pipeline:

```bash
python run_pipeline.py
```

This will:
1. Scrape GSMArena phone database
2. Scrape PhoneScoop US devices
3. Parse Apple official WiFi specifications
4. Scrape Samsung US Galaxy devices
5. Use cached TechSpecs data (if available) or fetch from API
6. Normalize and merge all data into `master_wifi_devices.csv`

## Output

The pipeline generates:
- Raw CSV files: `raw_gsmarena.csv`, `raw_phonescoop.csv`, `raw_apple_wifi.csv`, `raw_samsung.csv`
- Master CSV: `master_wifi_devices.csv` with normalized WiFi capabilities

## Data Schema

The master CSV includes comprehensive WiFi troubleshooting fields:

### Device Identification
- `brand`, `model` - Device manufacturer and model
- `source` - Data source (apple_official, samsung_us_official, phonescoop, gsmarena)
- `us_carrier` - US carrier availability flag

### WiFi Standards
- `wifi4`, `wifi5`, `wifi6`, `wifi6e`, `wifi7` - Boolean flags for supported standards

### Frequency Bands
- `band_2_4ghz`, `band_5ghz`, `band_6ghz` - Supported frequency bands
- `range_2_4ghz`, `range_5ghz`, `range_6ghz` - Qualitative range classification (short/medium/long)

### Performance Specifications
- `mimo_streams` - MIMO configuration (e.g., "2x2", "4x4")
- `mu_mimo` - Multi-user MIMO support
- `channel_width` - Supported channel widths (20/40/80/160/320 MHz)
- `max_phy_rate` - Maximum theoretical PHY rate (calculated if not explicit)

### NIC/Chipset Information
- `wifi_vendor` - WiFi chipset vendor (Qualcomm, Broadcom, MediaTek, etc.)
- `wifi_chipset` - Specific chipset model (e.g., "WCN7851", "BCM4389")
- `dfs_support` - DFS (Dynamic Frequency Selection) support for 5GHz

### Troubleshooting
- `troubleshooting_notes` - Device-specific troubleshooting hints
- `wlan_raw` - Original WiFi specification text from source

## Troubleshooting

- Check network connectivity if scraping fails
- Some sources may rate-limit requests (built-in delays included)
- Manual review recommended for source conflicts in audit logs

