#!/usr/bin/env python3
"""
WildHaven Real Product Scraper
Scrapes actual product data (images, specs, prices) from bird supply websites.
"""
import requests
from bs4 import BeautifulSoup
import json
import os
import time
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')
IMAGE_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
os.makedirs(IMAGE_DIR, exist_ok=True)

# Load existing products
with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Loaded {len(products)} products")

def scrape_perkypet():
    """Scrape Perky-Pet for real product images"""
    results = {}
    urls = [
        ('https://www.perkypet.com/bird-feeders', 'Bird Feeding'),
        ('https://www.perkypet.com/bird-houses', 'Backyard Habitat'),
        ('https://www.perkypet.com/bird-baths', 'Backyard Habitat'),
    ]
    for url, cat in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                print(f"  {url}: HTTP {r.status_code}")
                continue
            soup = BeautifulSoup(r.text, 'html.parser')
            # Find product items
            items = soup.select('.product-item, .product, .item, [class*="product"]')
            print(f"  {url}: {len(items)} items found")
            for item in items[:30]:
                img = item.find('img')
                name_el = item.find(['h2','h3','h4','a','span'], class_=re.compile('name|title|product', re.I))
                price_el = item.find(text=re.compile(r'\$[\d.]+'))
                if img:
                    src = img.get('src') or img.get('data-src') or ''
                    if src and not src.startswith('data:'):
                        if src.startswith('//'):
                            src = 'https:' + src
                        elif src.startswith('/'):
                            src = 'https://www.perkypet.com' + src
                        name = name_el.get_text(strip=True) if name_el else (img.get('alt','') or '')
                        price = 0
                        if price_el:
                            m = re.search(r'\$([\d.]+)', str(price_el))
                            if m:
                                price = float(m.group(1))
                        if name and src:
                            results[name] = {'image': src, 'price': price, 'category': cat}
            time.sleep(1)
        except Exception as e:
            print(f"  {url}: {e}")
    return results

def scrape_amazon_search(query, max_results=15):
    """Scrape Amazon search results for product images"""
    results = []
    url = f'https://www.amazon.com/s?k={query.replace(" ", "+")}'
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code != 200:
            print(f"  Amazon '{query}': HTTP {r.status_code}")
            return results
        soup = BeautifulSoup(r.text, 'html.parser')
        items = soup.select('[data-component-type="s-search-result"]')
        print(f"  Amazon '{query}': {len(items)} results")
        for item in items[:max_results]:
            img = item.select_one('img[src*="media-amazon"]')
            if not img:
                img = item.find('img', src=re.compile('amazon|media'))
            name_el = item.select_one('h2 a span, h2 span')
            price_el = item.select_one('.a-price .a-offscreen')
            if img and name_el:
                src = img.get('src') or ''
                name = name_el.get_text(strip=True)
                price = 0
                if price_el:
                    m = re.search(r'\$([\d.]+)', price_el.get_text())
                    if m:
                        price = float(m.group(1))
                if src and name and 'media-amazon' in src:
                    results.append({'name': name, 'image': src, 'price': price})
    except Exception as e:
        print(f"  Amazon '{query}': {e}")
    return results

def match_products(scraped_data, category_filter=None):
    """Match scraped images to our products by name similarity"""
    matched = 0
    for product in products:
        if category_filter and product.get('category') != category_filter:
            continue
        pname = product['name'].lower()
        for sname, sdata in scraped_data.items():
            sname_lower = sname.lower()
            # Check for keyword overlap
            p_words = set(pname.split())
            s_words = set(sname_lower.split())
            overlap = p_words & s_words
            # Filter out common words
            common = {'the', 'a', 'an', 'with', 'and', 'for', '-', 'bird', 'feeder'}
            meaningful = overlap - common
            if len(meaningful) >= 2 or (len(meaningful) >= 1 and len(p_words) <= 3):
                if not product.get('images') or product['images'][0].startswith('https://picsum'):
                    product['images'] = [sdata['image']]
                    if sdata['price'] > 0 and product.get('price', 0) == 0:
                        product['price'] = sdata['price']
                    matched += 1
                    break
    return matched

# Main scraping
print("\n=== Scraping Perky-Pet ===")
perkypet_data = scrape_perkypet()
print(f"Perky-Pet: {len(perkypet_data)} products scraped")
matched = match_products(perkypet_data)
print(f"Matched {matched} products")

print("\n=== Scraping Amazon ===")
amazon_queries = [
    ('bird feeder window', 'Bird Feeding'),
    ('squirrel proof bird feeder', 'Bird Feeding'),
    ('wooden bird house', 'Backyard Habitat'),
    ('bird bath solar', 'Backyard Habitat'),
    ('bird watching journal', 'Observation'),
    ('butterfly feeder bee house', 'Garden Nature'),
    ('bird feeder cleaning brush', 'Cleaning & Maintenance'),
]
for query, cat in amazon_queries:
    amz_results = scrape_amazon_search(query)
    print(f"  Got {len(amz_results)} results for '{query}'")
    # Match by category
    for r in amz_results:
        for product in products:
            if product.get('category') != cat:
                continue
            pname = product['name'].lower()
            rname = r['name'].lower()
            p_words = set(pname.split())
            r_words = set(rname.split())
            overlap = p_words & r_words
            common = {'the', 'a', 'an', 'with', 'and', 'for', '-', 'bird'}
            meaningful = overlap - common
            if len(meaningful) >= 2:
                current_imgs = product.get('images', [])
                if r['image'] not in current_imgs:
                    if len(current_imgs) < 2 or current_imgs[0].startswith('https://picsum'):
                        product['images'] = [r['image']] + [img for img in current_imgs if not img.startswith('https://picsum')][:1]
                        if r['price'] > 0:
                            product['price'] = r['price']
                    break
    time.sleep(2)

# Save updated products
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

# Stats
real_imgs = sum(1 for p in products if p.get('images') and not p['images'][0].startswith('https://picsum'))
picsum_imgs = sum(1 for p in products if p.get('images') and p['images'][0].startswith('https://picsum'))
print(f"\n=== Results ===")
print(f"Real images: {real_imgs}")
print(f"Still placeholder: {picsum_imgs}")
print(f"Total products: {len(products)}")
