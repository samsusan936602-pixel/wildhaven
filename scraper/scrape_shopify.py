#!/usr/bin/env python3
"""
WildHaven Image Scraper v5 — Scrape Shopify bird supply stores
Extracts real product images from cdn.shopify.com URLs.
"""
import requests
from bs4 import BeautifulSoup
import json
import os
import time
import re
import urllib.parse

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
}

BASE_DIR = os.path.join(os.path.dirname(__file__), '..')
OUTPUT_FILE = os.path.join(BASE_DIR, 'data', 'products.json')
IMAGE_DIR = os.path.join(BASE_DIR, 'assets', 'images', 'products')
os.makedirs(IMAGE_DIR, exist_ok=True)

with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Loaded {len(products)} products")

# Shopify store collection URLs
STORE_URLS = [
    # Birds Choice - multiple collections
    ("https://birdschoice.com/collections/bird-feeders", "Bird Feeding"),
    ("https://birdschoice.com/collections/window-bird-feeders", "Bird Feeding"),
    ("https://birdschoice.com/collections/squirrel-proof-bird-feeders", "Bird Feeding"),
    ("https://birdschoice.com/collections/hopper-bird-feeders", "Bird Feeding"),
    ("https://birdschoice.com/collections/tube-bird-feeders", "Bird Feeding"),
    ("https://birdschoice.com/collections/bird-houses", "Backyard Habitat"),
    ("https://birdschoice.com/collections/nesting-boxes", "Backyard Habitat"),
    ("https://birdschoice.com/collections/bird-baths", "Backyard Habitat"),
    ("https://birdschoice.com/collections/bee-houses", "Garden Nature"),
    ("https://birdschoice.com/collections/butterfly-houses", "Garden Nature"),
    ("https://birdschoice.com/collections/accessories", "Cleaning & Maintenance"),
    # Brome Bird Care
    ("https://store.bromebirdcare.com/collections/all", "Bird Feeding"),
    ("https://store.bromebirdcare.com/collections/accessories", "Cleaning & Maintenance"),
]

def scrape_shopify_collection(url, category):
    """Scrape a Shopify collection page for product images"""
    results = []
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code != 200:
            print(f"  [{url}] HTTP {r.status_code}")
            return results
        
        soup = BeautifulSoup(r.text, 'html.parser')
        
        # Shopify product images are usually in cdn.shopify.com
        imgs = soup.find_all('img')
        for img in imgs:
            src = img.get('src', '') or img.get('data-src', '') or ''
            if 'cdn.shopify.com' not in src:
                continue
            # Skip logos, icons, banners
            alt = img.get('alt', '').lower()
            if any(skip in alt for skip in ['logo', 'icon', 'banner', 'hero', 'background']):
                continue
            # Must look like a product image
            if any(kw in src for kw in ['products', 'product']):
                # Clean URL - remove size params, get larger version
                clean = re.sub(r'_\d+x\d+\.', '.', src)
                clean = re.sub(r'\?v=\d+', '', clean)
                if clean.startswith('//'):
                    clean = 'https:' + clean
                name = img.get('alt', '').strip()
                if name and len(name) > 3:
                    results.append({'name': name, 'image': clean, 'category': category})
        
        # Also check for data-src lazy loading
        for div in soup.find_all(attrs={'data-src': True}):
            src = div.get('data-src', '')
            if 'cdn.shopify.com' in src and 'products' in src:
                clean = re.sub(r'_\d+x\d+\.', '.', src)
                clean = re.sub(r'\?v=\d+', '', clean)
                if clean.startswith('//'):
                    clean = 'https:' + clean
                name = div.get('alt', '') or div.get('data-alt', '') or ''
                if name and len(name) > 3:
                    results.append({'name': name, 'image': clean, 'category': category})
                    
    except Exception as e:
        print(f"  [{url}] Error: {e}")
    
    # Deduplicate
    seen = set()
    unique = []
    for r in results:
        if r['image'] not in seen:
            seen.add(r['image'])
            unique.append(r)
    
    print(f"  [{url}] {len(unique)} unique product images")
    return unique

def download_image(url, filepath):
    """Download image to local file"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=15, stream=True)
        if r.status_code == 200 and len(r.content) > 3000:
            with open(filepath, 'wb') as f:
                for chunk in r.iter_content(1024):
                    f.write(chunk)
            return True
    except:
        pass
    return False

# ===== Scrape all stores =====
print("\n=== Scraping Shopify stores ===\n")

all_images = {}  # category -> list of {name, image}
for url, cat in STORE_URLS:
    if cat not in all_images:
        all_images[cat] = []
    results = scrape_shopify_collection(url, cat)
    all_images[cat].extend(results)
    time.sleep(1)

print("\n=== Image counts by category ===")
for cat, imgs in all_images.items():
    print(f"  {cat}: {len(imgs)} images")

# ===== Assign images to products =====
print("\n=== Assigning images to products ===\n")

assigned = 0
failed = 0

for product in products:
    cat = product.get('category', '')
    pid = product.get('id', 'unknown')
    sku = product.get('sku', pid)
    pname = product.get('name', '').lower()
    
    available = all_images.get(cat, [])
    
    if not available:
        print(f"  [{pid}] No images for {cat}")
        failed += 1
        continue
    
    # Try to match by name keywords
    best_match = None
    best_score = 0
    
    p_words = set(pname.split()) - {'the', 'a', 'an', 'with', 'and', 'for', '-', 'bird'}
    
    for item in available:
        sname = item['name'].lower()
        s_words = set(sname.split()) - {'the', 'a', 'an', 'with', 'and', 'for', '-', 'bird'}
        overlap = p_words & s_words
        score = len(overlap)
        if score > best_score:
            best_score = score
            best_match = item
    
    # If no good match, assign by index
    if best_score == 0:
        cat_products = [p for p in products if p.get('category') == cat]
        idx = cat_products.index(product) if product in cat_products else 0
        if idx < len(available):
            best_match = available[idx]
    
    if best_match:
        img_url = best_match['image']
        ext = '.jpg'
        if '.png' in img_url:
            ext = '.png'
        
        filename = f"{sku}{ext}"
        filepath = os.path.join(IMAGE_DIR, filename)
        
        if download_image(img_url, filepath):
            product['images'] = [f"/assets/images/products/{filename}"]
            
            # Try to get a second image
            cat_products = [p for p in products if p.get('category') == cat]
            idx = cat_products.index(product) if product in cat_products else 0
            second_idx = idx + len(cat_products)
            if second_idx < len(available):
                img2 = available[second_idx]
                filename2 = f"{sku}_2{ext}"
                filepath2 = os.path.join(IMAGE_DIR, filename2)
                if download_image(img2['image'], filepath2):
                    product['images'].append(f"/assets/images/products/{filename2}")
            
            assigned += 1
            print(f"  [{pid}] {product['name'][:40]} -> {filename}")
        else:
            # Use remote URL
            product['images'] = [img_url]
            assigned += 1
            print(f"  [{pid}] {product['name'][:40]} -> remote")
    else:
        print(f"  [{pid}] No match found")
        failed += 1

# Save updated products
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f"\n=== Summary ===")
print(f"Assigned: {assigned}")
print(f"Failed: {failed}")

local_count = sum(1 for p in products if p.get('images') and any(i.startswith('/assets/') for i in p['images']))
remote_count = sum(1 for p in products if p.get('images') and any(i.startswith('http') for i in p['images']))
print(f"Local images: {local_count}")
print(f"Remote images: {remote_count}")
