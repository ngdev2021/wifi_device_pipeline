"""
Chipset and NIC adapter mapping database.
Maps SoCs and device models to WiFi chipset vendors and capabilities.
"""
import re


# SoC to WiFi chipset mapping
# Many SoCs have integrated WiFi, so we can infer capabilities from SoC
SOC_TO_WIFI = {
    # Qualcomm Snapdragon 8 Series (Flagship)
    'snapdragon 8 gen 3': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True, 'max_mimo': '2x2'},
    'snapdragon 8 gen 2': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True, 'max_mimo': '2x2'},
    'snapdragon 8 gen 1': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True, 'max_mimo': '2x2'},
    'snapdragon 8cx gen 3': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True, 'max_mimo': '2x2'},
    'snapdragon 888': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True, 'max_mimo': '2x2'},
    'snapdragon 888+': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True, 'max_mimo': '2x2'},
    'snapdragon 865': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True, 'max_mimo': '2x2'},
    'snapdragon 865+': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True, 'max_mimo': '2x2'},
    'snapdragon 855': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 855+': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    
    # Qualcomm Snapdragon 7 Series (Mid-High)
    'snapdragon 7+ gen 3': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True, 'max_mimo': '2x2'},
    'snapdragon 7 gen 3': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True, 'max_mimo': '2x2'},
    'snapdragon 7+ gen 2': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True, 'max_mimo': '2x2'},
    'snapdragon 7 gen 1': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True, 'max_mimo': '2x2'},
    'snapdragon 778g': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True, 'max_mimo': '2x2'},
    'snapdragon 778g+': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True, 'max_mimo': '2x2'},
    'snapdragon 765g': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 750g': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    
    # Qualcomm Snapdragon 6 Series (Mid-Range)
    'snapdragon 6 gen 1': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True, 'max_mimo': '2x2'},
    'snapdragon 695': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 690': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 678': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 675': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    
    # Qualcomm Snapdragon 4 Series (Entry-Mid)
    'snapdragon 4 gen 2': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 4 gen 1': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 480': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    'snapdragon 460': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True, 'max_mimo': '2x2'},
    
    # Apple Silicon - A Series (iPhone/iPad)
    'a18 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'a18': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'a17 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'a16': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'a15': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'a14': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True, 'max_mimo': '2x2'},
    'a13': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True, 'max_mimo': '2x2'},
    'a12': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi5': True, 'max_mimo': '2x2'},
    'a11': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi5': True, 'max_mimo': '2x2'},
    
    # Apple Silicon - M Series (Mac)
    'm4': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'm3': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'm3 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'm3 max': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True, 'max_mimo': '2x2'},
    'm2': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    'm2 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    'm2 max': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    'm2 ultra': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    'm1': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    'm1 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    'm1 max': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    'm1 ultra': {'vendor': 'Broadcom', 'chipset': 'BCM4387', 'wifi6': True, 'max_mimo': '2x2'},
    
    # Samsung Exynos
    'exynos 2400': {'vendor': 'Samsung', 'chipset': 'Integrated', 'wifi6e': True, 'max_mimo': '2x2'},
    'exynos 2200': {'vendor': 'Samsung', 'chipset': 'Integrated', 'wifi6': True, 'max_mimo': '2x2'},
    'exynos 2100': {'vendor': 'Samsung', 'chipset': 'Integrated', 'wifi6': True, 'max_mimo': '2x2'},
    'exynos 990': {'vendor': 'Samsung', 'chipset': 'Integrated', 'wifi5': True, 'max_mimo': '2x2'},
    'exynos 9820': {'vendor': 'Samsung', 'chipset': 'Integrated', 'wifi5': True, 'max_mimo': '2x2'},
    'exynos 9810': {'vendor': 'Samsung', 'chipset': 'Integrated', 'wifi5': True, 'max_mimo': '2x2'},
    
    # MediaTek Dimensity (Flagship/Mid-High)
    'dimensity 9300': {'vendor': 'MediaTek', 'chipset': 'MT7996', 'wifi7': True, 'max_mimo': '2x2'},
    'dimensity 9200': {'vendor': 'MediaTek', 'chipset': 'MT7991', 'wifi7': True, 'max_mimo': '2x2'},
    'dimensity 9000': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6e': True, 'max_mimo': '2x2'},
    'dimensity 8200': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6e': True, 'max_mimo': '2x2'},
    'dimensity 8100': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'dimensity 8000': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'dimensity 7200': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'dimensity 7050': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'dimensity 7020': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'dimensity 1080': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'dimensity 1050': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    
    # MediaTek Helio (Mid-Range)
    'helio g99': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    'helio g96': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    'helio g95': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    'helio g90': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    'helio p95': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    'helio p90': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    
    # MediaTek MT Series (Entry-Mid)
    'mt6893': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'mt6891': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'mt6889': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    'mt6877': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'mt6875': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True, 'max_mimo': '2x2'},
    'mt6873': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True, 'max_mimo': '2x2'},
    
    # Intel (Laptops/Tablets)
    'intel core i9': {'vendor': 'Intel', 'chipset': 'AX411', 'wifi6e': True, 'max_mimo': '2x2'},
    'intel core i7': {'vendor': 'Intel', 'chipset': 'AX411', 'wifi6e': True, 'max_mimo': '2x2'},
    'intel core i5': {'vendor': 'Intel', 'chipset': 'AX201', 'wifi6': True, 'max_mimo': '2x2'},
    'intel core i3': {'vendor': 'Intel', 'chipset': 'AX201', 'wifi6': True, 'max_mimo': '2x2'},
    'intel atom': {'vendor': 'Intel', 'chipset': 'AX201', 'wifi6': True, 'max_mimo': '2x2'},
    
    # Unisoc (Entry-Level)
    'unisoc t820': {'vendor': 'Unisoc', 'chipset': 'Integrated', 'wifi5': True, 'max_mimo': '2x2'},
    'unisoc t770': {'vendor': 'Unisoc', 'chipset': 'Integrated', 'wifi5': True, 'max_mimo': '2x2'},
    'unisoc t760': {'vendor': 'Unisoc', 'chipset': 'Integrated', 'wifi5': True, 'max_mimo': '2x2'},
}

# Device model to chipset mapping (for known devices)
DEVICE_CHIPSET_MAP = {
    # Apple iPhone
    'iphone 16 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 16': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 15 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 15 pro max': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 15': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 15 plus': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 14 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 14 pro max': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 14': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 14 plus': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'iphone 13 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'iphone 13 pro max': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'iphone 13': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'iphone 13 mini': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'iphone 12 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'iphone 12': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'iphone 11 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'iphone 11': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    
    # Apple iPad
    'ipad pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'ipad air': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'ipad mini': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'ipad': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    
    # Samsung Galaxy S Series
    'galaxy s25': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'galaxy s25 ultra': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'galaxy s25+': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'galaxy s24': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'galaxy s24 ultra': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'galaxy s24+': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'galaxy s23': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy s23 ultra': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy s23+': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy s22': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy s22 ultra': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy s21': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'galaxy s20': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    
    # Samsung Galaxy Z Series (Fold/Flip)
    'galaxy z fold': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy z fold5': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy z fold4': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy z flip': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy z flip5': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'galaxy z flip4': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    
    # Samsung Galaxy Note Series
    'galaxy note': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'galaxy note 20': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    
    # Samsung Galaxy A Series (Mid-Range)
    'galaxy a54': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'galaxy a53': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True},
    'galaxy a34': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True},
    'galaxy a24': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True},
    
    # Google Pixel
    'pixel 9': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 9 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 8': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 8 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 8a': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 7': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 7 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 7a': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 6': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 6 pro': {'vendor': 'Broadcom', 'chipset': 'BCM4389', 'wifi6e': True},
    'pixel 6a': {'vendor': 'Broadcom', 'chipset': 'BCM4375', 'wifi6': True},
    'pixel 5': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True},
    
    # OnePlus
    'oneplus 12': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'oneplus 11': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'oneplus 10 pro': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'oneplus 10t': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'oneplus 9': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'oneplus 9 pro': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'oneplus 8': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'oneplus nord': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    
    # Xiaomi
    'xiaomi 14': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'xiaomi 14 pro': {'vendor': 'Qualcomm', 'chipset': 'WCN7851', 'wifi7': True},
    'xiaomi 13': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'xiaomi 13 pro': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'xiaomi 12': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'redmi note': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True},
    'redmi': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi5': True},
    'poco': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    
    # Motorola
    'moto edge': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'moto g': {'vendor': 'Qualcomm', 'chipset': 'WCN3998', 'wifi5': True},
    'motorola edge': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'motorola razr': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    
    # Nothing Phone
    'nothing phone': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'nothing phone 2': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    
    # ASUS
    'asus rog phone': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'asus zenfone': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    
    # Realme
    'realme gt': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    'realme': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True},
    
    # Oppo
    'oppo find': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'oppo reno': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6': True},
    
    # Vivo
    'vivo x': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'vivo': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True},
    
    # Honor
    'honor magic': {'vendor': 'Qualcomm', 'chipset': 'WCN6856', 'wifi6e': True},
    'honor': {'vendor': 'MediaTek', 'chipset': 'MT6639', 'wifi6': True},
}

# WiFi chipset capabilities database
CHIPSET_CAPABILITIES = {
    # Qualcomm WiFi 7
    'WCN7851': {
        'wifi7': True, 'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '320',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '688', 'max_phy_5ghz': '2882', 'max_phy_6ghz': '5764'
    },
    
    # Qualcomm WiFi 6E
    'WCN6856': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    'WCN6855': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    
    # Qualcomm WiFi 6
    'WCN6851': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402'
    },
    
    # Qualcomm WiFi 5
    'WCN3998': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    'WCN3995': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    'WCN3990': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    
    # Broadcom WiFi 6E
    'BCM4389': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    'BCM4388': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    
    # Broadcom WiFi 6
    'BCM4387': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '1201'
    },
    'BCM4375': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '1201'
    },
    'BCM4378': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '1201'
    },
    
    # Broadcom WiFi 5
    'BCM4375B0': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    
    # MediaTek WiFi 7
    'MT7996': {
        'wifi7': True, 'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '320',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '688', 'max_phy_5ghz': '2882', 'max_phy_6ghz': '5764'
    },
    'MT7991': {
        'wifi7': True, 'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '320',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '688', 'max_phy_5ghz': '2882', 'max_phy_6ghz': '5764'
    },
    
    # MediaTek WiFi 6E
    'MT6639': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    'MT6635': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    
    # MediaTek WiFi 6
    'MT6631': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '1201'
    },
    'MT6630': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '1201'
    },
    
    # MediaTek WiFi 5
    'MT6625': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    
    # Intel WiFi 6E
    'AX411': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    'AX211': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
    
    # Intel WiFi 6
    'AX201': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402'
    },
    'AX200': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402'
    },
    
    # Intel WiFi 5
    'AC 9560': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    'AC 9260': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    
    # Realtek WiFi 6
    'RTL8852BE': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '1201'
    },
    'RTL8852AE': {
        'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '1201'
    },
    'RTL8822CE': {
        'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz'], 'max_mimo': '2x2', 'max_channel_width': '80',
        'mu_mimo': False, 'dfs': True, 'max_phy_2ghz': '150', 'max_phy_5ghz': '866'
    },
    
    # Samsung Integrated (Exynos)
    'Integrated': {
        'wifi6e': True, 'wifi6': True, 'wifi5': True, 'wifi4': True,
        'bands': ['2.4ghz', '5ghz', '6ghz'], 'max_mimo': '2x2', 'max_channel_width': '160',
        'mu_mimo': True, 'dfs': True, 'max_phy_2ghz': '574', 'max_phy_5ghz': '2402', 'max_phy_6ghz': '2402'
    },
}


def identify_chipset(brand, model, soc=None, wlan_text=''):
    """
    Identify WiFi chipset vendor and model from device info.
    Returns dict with vendor, chipset, and inferred capabilities.
    """
    result = {
        'wifi_vendor': None,
        'wifi_chipset': None,
        'mu_mimo': None,
        'dfs_support': None
    }
    
    # Normalize inputs
    brand_lower = str(brand).lower().strip()
    model_lower = str(model).lower().strip()
    soc_lower = str(soc).lower().strip() if soc else ''
    wlan_lower = str(wlan_text).lower()
    
    # Try device-specific mapping first
    for device_pattern, chipset_info in DEVICE_CHIPSET_MAP.items():
        if device_pattern in model_lower:
            result['wifi_vendor'] = chipset_info.get('vendor')
            result['wifi_chipset'] = chipset_info.get('chipset')
            break
    
    # Try SoC mapping
    if not result['wifi_vendor'] and soc_lower:
        for soc_pattern, chipset_info in SOC_TO_WIFI.items():
            if soc_pattern in soc_lower:
                result['wifi_vendor'] = chipset_info.get('vendor')
                result['wifi_chipset'] = chipset_info.get('chipset')
                break
    
    # Look up chipset capabilities
    if result['wifi_chipset'] and result['wifi_chipset'] in CHIPSET_CAPABILITIES:
        caps = CHIPSET_CAPABILITIES[result['wifi_chipset']]
        result['mu_mimo'] = caps.get('mu_mimo', None)
        result['dfs_support'] = caps.get('dfs', None)
    
    # Infer from brand (fallback)
    if not result['wifi_vendor']:
        if 'apple' in brand_lower:
            result['wifi_vendor'] = 'Broadcom'
        elif 'samsung' in brand_lower:
            result['wifi_vendor'] = 'Qualcomm'  # Most US Samsung use Qualcomm
        elif 'google' in brand_lower or 'pixel' in model_lower:
            result['wifi_vendor'] = 'Broadcom'
        elif 'oneplus' in brand_lower or 'oneplus' in model_lower:
            result['wifi_vendor'] = 'Qualcomm'
        elif 'xiaomi' in brand_lower or 'redmi' in model_lower or 'poco' in model_lower:
            # Xiaomi uses both Qualcomm and MediaTek
            if 'snapdragon' in wlan_lower or 'qualcomm' in wlan_lower:
                result['wifi_vendor'] = 'Qualcomm'
            else:
                result['wifi_vendor'] = 'MediaTek'
        elif 'motorola' in brand_lower or 'moto' in model_lower:
            result['wifi_vendor'] = 'Qualcomm'
        elif any(x in brand_lower for x in ['oppo', 'vivo', 'realme', 'honor']):
            # Chinese brands use both Qualcomm and MediaTek
            if 'snapdragon' in wlan_lower or 'qualcomm' in wlan_lower:
                result['wifi_vendor'] = 'Qualcomm'
            else:
                result['wifi_vendor'] = 'MediaTek'
        elif 'asus' in brand_lower:
            result['wifi_vendor'] = 'Qualcomm'
        elif 'intel' in brand_lower or 'intel' in soc_lower:
            result['wifi_vendor'] = 'Intel'
    
    # Infer DFS support from WiFi standard and bands
    if result['dfs_support'] is None:
        # WiFi 5+ on 5GHz typically supports DFS
        if any(term in wlan_lower for term in ['ac', 'ax', 'be', '5ghz', 'dual']):
            result['dfs_support'] = True
    
    # Infer MU-MIMO from WiFi standard
    if result['mu_mimo'] is None:
        # WiFi 5 (ac) Wave 2 and WiFi 6+ support MU-MIMO
        if any(term in wlan_lower for term in ['ax', 'be', '6e', 'wifi 6', 'wifi 7']):
            result['mu_mimo'] = True
        elif 'ac' in wlan_lower and 'wave 2' in wlan_lower:
            result['mu_mimo'] = True
    
    return result


def calculate_theoretical_phy(wifi_standard, mimo_streams, channel_width, band='5ghz'):
    """
    Calculate theoretical maximum PHY rate based on WiFi standard, MIMO, and channel width.
    Returns PHY rate in Mbps.
    """
    # Parse MIMO streams
    mimo_count = 1
    if isinstance(mimo_streams, str):
        if 'x' in mimo_streams:
            try:
                mimo_count = int(mimo_streams.split('x')[0])
            except:
                mimo_count = 1
        elif mimo_streams.isdigit():
            mimo_count = int(mimo_streams)
    
    # Parse channel width
    width_mhz = 20
    if isinstance(channel_width, str):
        # Extract largest width mentioned
        for w in ['320', '160', '80', '40', '20']:
            if w in channel_width:
                width_mhz = int(w)
                break
    
    # Base rates per standard (Mbps per spatial stream at 20MHz)
    base_rates = {
        'wifi4': 72.2,   # 802.11n
        'wifi5': 86.7,   # 802.11ac (VHT80)
        'wifi6': 1201,   # 802.11ax (HE80, 1024-QAM)
        'wifi6e': 1201, # Same as WiFi 6
        'wifi7': 1441,  # 802.11be (HE80, 4096-QAM)
    }
    
    # Determine which standard to use
    standard_key = None
    if wifi_standard == 'wifi7' or wifi_standard == 'be':
        standard_key = 'wifi7'
    elif wifi_standard == 'wifi6e' or wifi_standard == '6e':
        standard_key = 'wifi6e'
    elif wifi_standard == 'wifi6' or wifi_standard == 'ax':
        standard_key = 'wifi6'
    elif wifi_standard == 'wifi5' or wifi_standard == 'ac':
        standard_key = 'wifi5'
    elif wifi_standard == 'wifi4' or wifi_standard == 'n':
        standard_key = 'wifi4'
    
    if not standard_key:
        return None
    
    # Get base rate
    base_rate = base_rates.get(standard_key, base_rates['wifi5'])
    
    # Calculate: base_rate * (channel_width / 20) * mimo_streams
    # Note: This is simplified; actual rates vary by modulation and guard interval
    phy_rate = base_rate * (width_mhz / 20) * mimo_count
    
    # Round to nearest reasonable value
    if phy_rate > 1000:
        phy_rate = round(phy_rate / 100) * 100
    else:
        phy_rate = round(phy_rate / 10) * 10
    
    return int(phy_rate)


def classify_range(band, wifi_standard, mimo_streams):
    """
    Classify expected WiFi range qualitatively.
    Returns: 'short', 'medium', 'long'
    """
    # 2.4GHz has longer range than 5GHz, which has longer range than 6GHz
    if '2.4' in str(band).lower():
        return 'long'
    elif '5' in str(band).lower():
        return 'medium'
    elif '6' in str(band).lower():
        return 'short'
    
    # Default based on standard (newer standards often have better range)
    if wifi_standard in ['wifi6', 'wifi6e', 'wifi7']:
        return 'medium'
    else:
        return 'medium'

