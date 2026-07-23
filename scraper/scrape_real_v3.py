#!/usr/bin/env python3
"""
WildHaven Real Image Scraper v3
Scrapes Amazon search results, downloads real product images,
assigns unique image per product. No reuse, no placeholders.
"""
import requests
from bs4 import BeautifulSoup
import json
import os
import time
import re
import hashlib

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Cache-Control': 'max-age=0',
}

BASE_DIR = os.path.join(os.path.dirname(__file__), '..')
OUTPUT_FILE = os.path.join(BASE_DIR, 'data', 'products.json')
IMAGE_DIR = os.path.join(BASE_DIR, 'assets', 'images', 'products')
os.makedirs(IMAGE_DIR, exist_ok=True)

with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Loaded {len(products)} products")

# Amazon search queries per category
SEARCH_QUERIES = {
    'Bird Feeding': [
        'window bird feeder', 'hanging bird feeder tube', 'squirrel proof bird feeder',
        'cedar wood bird feeder', 'bird feeder starter kit', 'hummingbird nectar feeder',
        'suet cake feeder', 'bird seed scoop', 'bird feeder pole system',
        'bird feeder weather dome', 'nyjer seed feeder sock', 'peanut mesh feeder',
        'oriole fruit feeder', 'bird feeding station multi hook',
    ],
    'Backyard Habitat': [
        'cedar bird house', 'wooden bird house rustic', 'bluebird nesting box',
        'bird bath solar fountain', 'ceramic bird bath', 'hanging bird bath',
        'bird nesting box woodpecker', 'owl nesting box', 'roosting box winter birds',
        'bird perch station', 'garden trellis cedar', 'decorative bird house victorian',
        'wren bird house', 'purple martin house', 'bird bath heater winter',
    ],
    'Observation': [
        'bird watching journal notebook', 'bird identification guide book',
        'bird identification flash cards', 'bird call audio cd',
        'binocular strap padded', 'field guide pouch waterproof', 'birding backpack',
        'bird photography field guide', 'bird sound recorder digital',
        'folding stool outdoor', 'bird watching tripod', 'birding life list journal',
        'compact binoculars birding', 'bird migration map', 'nature notebook field',
    ],
    'Garden Nature': [
        'butterfly feeder', 'butterfly house wooden', 'mason bee house bamboo',
        'pollinator planter box', 'bee watering station', 'wildlife wind chime bamboo',
        'garden stone sign bird', 'copper rain gauge', 'solar garden path lights',
        'hummingbird garden flag', 'ladybug house', 'bat shelter box',
        'toad house ceramic', 'wildflower seed mix pollinator', 'firefly habitat kit',
    ],
    'Cleaning & Maintenance': [
        'bird feeder cleaning brush', 'feeder cleaning kit', 'birdbath cleaning brush',
        'bird feeder cleaner spray', 'bird feeder replacement parts',
        'suction cups replacement window feeder', 'bird seed storage container airtight',
        'seed scoop with clip', 'bird bath fountain pump solar', 'feeder scraper tool',
        'ant moat hummingbird feeder', 'feeder mounting bracket deck',
        'cleaning gloves waterproof', 'feeder liner disposable', 'seed catch tray',
    ],
}

def scrape_amazon_search(query, max_results=20):
    """Scrape Amazon search results, return list of {name, image, price}"""
    results = []
    url = f'https://www.amazon.com/s?k={query.replace(" ", "+")}'
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code != 200:
            print(f"  [{query}] HTTP {r.status_code}")
            return results
        soup = BeautifulSoup(r.text, 'html.parser')
        items = soup.select('[data-component-type="s-search-result"]')
        if not items:
            # Try alternative selectors
            items = soup.select('.s-result-item')
        for item in items[:max_results]:
            try:
                # Get image
                img = None
                img_els = item.select('img')
                for el in img_els:
                    src = el.get('src', '')
                    if 'media-amazon' in src and 'transparent' not in src:
                        img = src
                        break
                    src = el.get('data-src', '')
                    if 'media-amazon' in src:
                        img = src
                        break
                if not img:
                    continue
                
                # Get high-res version
                img = re.sub(r'\._AC_\w+\.', '.', img) if 'media-amazon' in img else img
                
                # Get name
                name_el = item.select_one('h2 a span, h2 span, .a-text-normal')
                name = name_el.get_text(strip=True) if name_el else ''
                if not name:
                    continue
                
                # Get price
                price = 0
                price_el = item.select_one('.a-price .a-offscreen, .a-price')
                if price_el:
                    m = re.search(r'\$([\d.]+)', price_el.get_text())
                    if m:
                        price = float(m.group(1))
                
                results.append({'name': name, 'image': img, 'price': price})
            except:
                continue
        print(f"  [{query}] {len(results)} products")
    except Exception as e:
        print(f"  [{query}] Error: {e}")
    return results

def download_image(url, filepath):
    """Download image to local file"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=15, stream=True)
        if r.status_code == 200:
            with open(filepath, 'wb') as f:
                for chunk in r.iter_content(1024):
                    f.write(chunk)
            return True
    except:
        pass
    return False

# ===== Main =====
print("\n=== Scraping Amazon for real product images ===\n")

# Collect images per category
category_images = {cat: [] for cat in SEARCH_QUERIES.keys()}

for category, queries in SEARCH_QUERIES.items():
    print(f"\n--- {category} ---")
    for query in queries:
        results = scrape_amazon_search(query)
        for r in results:
            # Avoid duplicates
            if r['image'] not in [x['image'] for x in category_images[category]]:
                category_images[category].append(r)
        time.sleep(2)  # Rate limit between searches
    print(f"  Total unique images for {category}: {len(category_images[category])}")

# Assign images to products
print("\n=== Assigning images to products ===\n")
assigned = 0
failed = 0

for product in products:
    cat = product.get('category', '')
    pid = product.get('id', 'unknown')
    sku = product.get('sku', pid)
    
    available = category_images.get(cat, [])
    
    if not available:
        print(f"  [{pid}] No images for category {cat}")
        failed += 1
        continue
    
    # Pick image based on product index within category
    cat_products = [p for p in products if p.get('category') == cat]
    idx = cat_products.index(product)
    
    if idx < len(available):
        img_data = available[idx]
        img_url = img_data['image']
        
        # Download to local
        ext = '.jpg'
        if '.png' in img_url:
            ext = '.png'
        filename = f"{sku}{ext}"
        filepath = os.path.join(IMAGE_DIR, filename)
        
        if download_image(img_url, filepath):
            local_path = f"/assets/images/products/{filename}"
            product['images'] = [local_path]
            
            # If we have a second image available
            if idx + len(cat_products) < len(available):
                img2 = available[idx + len(cat_products)]
                filename2 = f"{sku}_2{ext}"
                filepath2 = os.path.join(IMAGE_DIR, filename2)
                if download_image(img2['image'], filepath2):
                    product['images'].append(f"/assets/images/products/{filename2}")
            
            # Update price if Amazon price is available
            if img_data['price'] > 0:
                product['amazon_price'] = img_data['price']
            
            assigned += 1
            print(f"  [{pid}] {product['name'][:40]} -> {filename}")
        else:
            # Use remote URL as fallback
            product['images'] = [img_url]
            assigned += 1
            print(f"  [{pid}] {product['name'][:40]} -> remote (download failed)")
    else:
        print(f"  [{pid}] Not enough images (idx={idx}, avail={len(available)})")
        failed += 1

# Save updated products.json
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f"\n=== Summary ===")
print(f"Assigned: {assigned}")
print(f"Failed: {failed}")
print(f"Total: {len(products)}")

# Count local vs remote
local_count = sum(1 for p in products if p.get('images') and p['images'][0].startswith('/assets/'))
remote_count = sum(1 for p in products if p.get('images') and p['images'][0].startswith('http'))
print(f"Local images: {local_count}")
print(f"Remote images: {remote_count}")
