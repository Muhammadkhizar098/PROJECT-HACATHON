"""Scraper for Banggood category pages using requests + BeautifulSoup.
It saves results to a CSV. Pagination is implemented by appending page parameter where applicable.
NOTE: Banggood may change layout -- selectors may need updates.
"""
import os
import csv
import time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm
import yaml

CONFIG_PATH = 'config.yaml'

def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

def make_category_url(category, page=1):
    # Banggood category URLs vary; user may need to adjust. This is a best-effort template.
    base = f'https://www.banggood.com/search/{category}.html'
    if page > 1:
        return f'{base}?page={page}'
    return base

def parse_product_card(card):
    # Attempt common patterns; may need updates for exact site structure.
    title_tag = card.find('a', {'class': 'product-title'}) or card.find('a', href=True)
    title = title_tag.get_text(strip=True) if title_tag else None
    url = urljoin('https://www.banggood.com/', title_tag['href']) if title_tag and title_tag.has_attr('href') else None

    price = None
    price_tag = card.find(attrs={'class':'price'}) or card.find('span', {'class':'price'})
    if price_tag:
        price = price_tag.get_text(strip=True)

    rating = None
    rating_tag = card.find('span', {'class':'rating'}) or card.find('i', {'class':'rating'})
    if rating_tag:
        rating = rating_tag.get_text(strip=True)

    reviews = None
    reviews_tag = card.find('span', {'class':'reviews'}) or card.find('em', {'class':'review-count'})
    if reviews_tag:
        reviews = reviews_tag.get_text(strip=True)

    return {
        'title': title,
        'url': url,
        'price_raw': price,
        'rating_raw': rating,
        'reviews_raw': reviews
    }

def scrape_category(category, pages=2):
    results = []
    for page in range(1, pages+1):
        url = make_category_url(category, page)
        print(f'Scraping {url}')
        try:
            r = requests.get(url, timeout=15, headers={'User-Agent':'Mozilla/5.0'})
            r.raise_for_status()
        except Exception as e:
            print(f'Failed to fetch {url}: {e}')
            break
        soup = BeautifulSoup(r.text, 'lxml')
        # Common product card container selectors (may need adjustment)
        cards = soup.select('.prolist-item') or soup.select('.product-item') or soup.select('.search-product-item')
        if not cards:
            # Fallback: try listing anchor elements
            cards = soup.select('div.product') or soup.select('li.item')
        if not cards:
            print('No product cards found on page; site structure likely different.')
            break
        for c in cards:
            parsed = parse_product_card(c)
            parsed['category'] = category
            results.append(parsed)
        time.sleep(1)  # be polite
    return results

def save_to_csv(records, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['category','title','url','price_raw','rating_raw','reviews_raw'])
        writer.writeheader()
        for r in records:
            writer.writerow(r)

def main():
    cfg = load_config()
    categories = cfg.get('categories', [])[:]
    pages = cfg.get('pages_per_category', 2)
    all_records = []
    for cat in categories:
        recs = scrape_category(cat, pages=pages)
        all_records.extend(recs)
    out = cfg.get('output_csv', 'data/raw_products.csv')
    save_to_csv(all_records, out)
    print(f'Saved {len(all_records)} records to {out}')

if __name__ == '__main__':
    main()
