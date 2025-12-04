# Normalization Enhancements

## Overview

The normalization logic has been significantly enhanced to extract more detailed WiFi troubleshooting information from raw device specifications.

## New Features

### 1. NIC/Chipset Identification

The pipeline now identifies WiFi chipset vendors and models:
- **Vendor Detection**: Qualcomm, Broadcom, MediaTek, Samsung
- **Chipset Model**: Specific models like WCN7851, BCM4389, MT7996
- **Mapping Sources**: 
  - Device-specific mappings (iPhone, Galaxy, Pixel)
  - SoC-to-WiFi chipset mapping
  - Brand-based inference

### 2. Enhanced PHY Rate Calculation

- **Explicit Extraction**: Parses PHY rates from spec text
- **Theoretical Calculation**: Calculates max PHY based on:
  - WiFi standard (WiFi 4/5/6/6E/7)
  - MIMO configuration (1x1, 2x2, 4x4)
  - Channel width (20/40/80/160/320 MHz)
- **Band-specific**: Different rates for 2.4GHz, 5GHz, 6GHz

### 3. DFS Support Detection

- **Dynamic Frequency Selection**: Identifies DFS support for 5GHz band
- **Troubleshooting Note**: Adds note about potential connection delays during radar detection
- **Inference**: Automatically infers DFS support from WiFi 5+ standards

### 4. MU-MIMO Detection

- **Multi-User MIMO**: Identifies MU-MIMO capability
- **Standard-based**: Infers from WiFi 5 Wave 2, WiFi 6, WiFi 6E, WiFi 7
- **Chipset-based**: Uses chipset database for known devices

### 5. Channel Width Inference

- **Explicit Parsing**: Extracts channel widths from spec text
- **Standard-based Inference**: 
  - WiFi 7 → 320 MHz
  - WiFi 6E → 160 MHz
  - WiFi 6 → 80 MHz
  - WiFi 5 → 80 MHz
  - WiFi 4 → 40 MHz

### 6. Range Classification

- **Qualitative Classification**: short, medium, long
- **Band-based**: 
  - 2.4GHz → long range
  - 5GHz → medium range
  - 6GHz → short range
- **Standard-aware**: Considers WiFi standard improvements

## Chipset Database

The `chipset_mapping.py` module contains:

### SoC Mappings
- Qualcomm Snapdragon (8 Gen 3, 8 Gen 2, 888, 865, etc.)
- Apple Silicon (A18 Pro, A17 Pro, M3, M2, M1)
- Samsung Exynos
- MediaTek Dimensity

### Device Mappings
- Apple iPhone/iPad models
- Samsung Galaxy series
- Google Pixel devices

### Chipset Capabilities
- WiFi standards supported
- Frequency bands
- Max MIMO configuration
- Max channel width
- MU-MIMO support
- DFS support
- Theoretical PHY rates per band

## Usage

The enhancements are automatically applied during normalization. No changes needed to pipeline execution:

```bash
python run_pipeline.py
```

The enhanced fields will appear in `master_wifi_devices.csv`:
- `wifi_vendor` - Chipset vendor
- `wifi_chipset` - Chipset model
- `mu_mimo` - MU-MIMO support
- `dfs_support` - DFS support
- `range_2_4ghz`, `range_5ghz`, `range_6ghz` - Range classifications
- Enhanced `max_phy_rate` with calculated values
- Enhanced `channel_width` with inferred values

## Extending the Database

To add new chipset mappings, edit `chipset_mapping.py`:

1. **Add SoC mapping**:
```python
SOC_TO_WIFI['new soc name'] = {
    'vendor': 'VendorName',
    'chipset': 'ChipsetModel',
    'wifi7': True,
    'max_mimo': '2x2'
}
```

2. **Add device mapping**:
```python
DEVICE_CHIPSET_MAP['device model'] = {
    'vendor': 'VendorName',
    'chipset': 'ChipsetModel',
    'wifi6e': True
}
```

3. **Add chipset capabilities**:
```python
CHIPSET_CAPABILITIES['ChipsetModel'] = {
    'wifi7': True,
    'bands': ['2.4ghz', '5ghz', '6ghz'],
    'max_mimo': '2x2',
    'max_channel_width': '320',
    'mu_mimo': True,
    'dfs': True
}
```

## Benefits for Troubleshooting

1. **NIC Identification**: Quickly identify if issues are chipset-specific
2. **PHY Rate Validation**: Compare expected vs. actual throughput
3. **DFS Awareness**: Understand 5GHz connection delays
4. **MU-MIMO Optimization**: Ensure router compatibility
5. **Range Expectations**: Set proper expectations for signal strength
6. **Channel Width**: Verify router configuration matches device capabilities

