"""Run exploratory analyses (at least 5). Saves PNG plots to `outputs/` and prints summary stats."""
import os
import pandas as pd
import matplotlib.pyplot as plt
import yaml

CONFIG_PATH = 'config.yaml'

def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

def ensure_out(path):
    os.makedirs(path, exist_ok=True)

def plot_price_distribution(df, outdir):
    ensure_out(outdir)
    fig, ax = plt.subplots()
    df.dropna(subset=['price']).boxplot(column=['price'], by='category', ax=ax)
    plt.title('Price distribution by category')
    plt.suptitle('')
    plt.xticks(rotation=45)
    plt.savefig(os.path.join(outdir,'price_distribution.png'))
    plt.close(fig)

def rating_vs_price(df, outdir):
    ensure_out(outdir)
    fig, ax = plt.subplots()
    sample = df.dropna(subset=['price','rating'])
    ax.scatter(sample['price'], sample['rating'], alpha=0.6)
    ax.set_xlabel('Price')
    ax.set_ylabel('Rating')
    ax.set_title('Rating vs Price')
    plt.savefig(os.path.join(outdir,'rating_vs_price.png'))
    plt.close(fig)

def top_reviewed(df, outdir):
    ensure_out(outdir)
    top = df.sort_values('reviews', ascending=False).head(20)
    fig, ax = plt.subplots(figsize=(8,6))
    ax.barh(top['title'].str.slice(0,40), top['reviews'])
    ax.invert_yaxis()
    ax.set_title('Top 20 reviewed products')
    plt.savefig(os.path.join(outdir,'top_reviewed.png'))
    plt.close(fig)

def best_value_metric(df, outdir):
    ensure_out(outdir)
    # value = rating / price (higher is better)
    df['value_metric'] = df.apply(lambda r: (r['rating']/r['price']) if pd.notna(r['rating']) and pd.notna(r['price']) and r['price']>0 else None, axis=1)
    best = df.sort_values('value_metric', ascending=False).groupby('category').head(5)
    fig, ax = plt.subplots(figsize=(8,6))
    ax.barh(best['title'].str.slice(0,40), best['value_metric'])
    ax.invert_yaxis()
    ax.set_title('Best value products (rating/price)')
    plt.savefig(os.path.join(outdir,'best_value.png'))
    plt.close(fig)

def stock_availability_analysis(df, outdir):
    ensure_out(outdir)
    # Note: we don't have stock field from scraper; demonstrate using reviews>0 as proxy
    summary = df.groupby('category').apply(lambda g: (g['reviews']>0).mean()).reset_index(name='availability_proxy')
    fig, ax = plt.subplots()
    ax.bar(summary['category'], summary['availability_proxy'])
    ax.set_ylabel('Proxy availability (reviews>0 fraction)')
    plt.xticks(rotation=45)
    ax.set_title('Stock availability proxy by category')
    plt.savefig(os.path.join(outdir,'stock_availability.png'))
    plt.close(fig)

def main():
    cfg = load_config()
    cleaned = cfg.get('cleaned_csv','data/cleaned_products.csv')
    outdir = 'outputs'
    if not os.path.exists(cleaned):
        print('Cleaned file not found. Run cleaner first.')
        return
    df = pd.read_csv(cleaned)
    # Ensure correct dtypes
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    df['reviews'] = pd.to_numeric(df['reviews'], errors='coerce')

    plot_price_distribution(df, outdir)
    rating_vs_price(df, outdir)
    top_reviewed(df, outdir)
    best_value_metric(df, outdir)
    stock_availability_analysis(df, outdir)

    # Print summary stats
    print('Average price per category:')
    print(df.groupby('category')['price'].mean())
    print('\nAverage rating per category:')
    print(df.groupby('category')['rating'].mean())

if __name__ == '__main__':
    main()
