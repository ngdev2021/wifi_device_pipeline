"""View the cached TechSpecs products dataframe."""
import pandas as pd

df = pd.read_csv('techspecs_products_cache.csv', encoding='utf-8', quoting=1)

print('='*80)
print('TechSpecs Cached Products - Sorted by Brand, then Release Date')
print('='*80)
print(f'\nTotal: {len(df)} products')
print(f'Products with WiFi info: {df[df["wifi_raw"] != ""].shape[0]}')

print('\n' + '='*80)
print('Sample Products (first 20):')
print('='*80)
display_cols = ['brand', 'model', 'category', 'release_date']
print(df[display_cols].head(20).to_string(index=False))

print('\n' + '='*80)
print('Brand Summary:')
print('='*80)
print(df['brand'].value_counts().to_string())

print('\n' + '='*80)
print('Category Summary:')
print('='*80)
print(df['category'].value_counts().to_string())

print('\n' + '='*80)
print('Sample WiFi Data:')
print('='*80)
wifi_products = df[df['wifi_raw'] != ''].head(5)
for idx, row in wifi_products.iterrows():
    print(f"\n{row['brand']} {row['model']}:")
    print(f"  WiFi Fields: {row['wifi_fields']}")
    print(f"  WiFi Raw: {row['wifi_raw'][:100]}...")

