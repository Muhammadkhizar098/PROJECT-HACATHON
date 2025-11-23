"""Load raw CSV, clean price/rating/review fields, create derived features, and save cleaned CSV."""
import os
import pandas as pd
import yaml
import re

CONFIG_PATH = 'config.yaml'

def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

def clean_price(price_raw):
    if pd.isna(price_raw):
        return None
    s = str(price_raw)
    # remove currency symbols and commas, keep digits and dot
    s = re.sub(r'[^0-9.,]', '', s)
    s = s.replace(',', '')
    try:
        return float(s)
    except:
        return None

def clean_rating(r):
    if pd.isna(r):
        return None
    s = str(r)
    m = re.search(r'([0-9]+\.?[0-9]*)', s)
    return float(m.group(1)) if m else None

def clean_reviews(rv):
    if pd.isna(rv):
        return 0
    s = str(rv)
    s = re.sub(r'[^0-9]', '', s)
    try:
        return int(s) if s else 0
    except:
        return 0

def main():
    cfg = load_config()
    raw = cfg.get('output_csv','data/raw_products.csv')
    cleaned = cfg.get('cleaned_csv','data/cleaned_products.csv')
    os.makedirs(os.path.dirname(cleaned), exist_ok=True)
    if not os.path.exists(raw):
        print(f'Raw file {raw} not found. Run scraper first.')
        return
    df = pd.read_csv(raw)
    df['price'] = df['price_raw'].apply(clean_price)
    df['rating'] = df['rating_raw'].apply(clean_rating)
    df['reviews'] = df['reviews_raw'].apply(clean_reviews)
    # Derived features
    df['price_per_review'] = df.apply(lambda r: (r['price'] / r['reviews']) if r['price'] and r['reviews']>0 else None, axis=1)
    df['is_cheap'] = df['price'].apply(lambda x: True if x is not None and x < df['price'].median(skipna=True) else False)

    # Basic cleaning
    df['title'] = df['title'].fillna('Unknown Product')
    df.to_csv(cleaned, index=False)
    print(f'Cleaned data saved to {cleaned}. Rows: {len(df)}')

if __name__ == '__main__':
    main()
