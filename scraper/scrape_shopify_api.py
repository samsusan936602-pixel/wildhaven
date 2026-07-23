#!/usr/bin/env python3
"""
WildHaven Image Scraper v6 — Shopify Product API
Shopify stores expose /products.json and /collections/{handle}/products.json
This gives us real product data with images directly.
"""
import requests
import json
import os
import time
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json',
}

BASE_DIR = os.path.join(os.path.dirname(__file__), '..')
OUTPUT_FILE = os.path.join(BASE_DIR, 'data', 'products.json')
IMAGE_DIR = os.path.join(BASE_DIR, 'assets', 'images', 'products')
os.makedirs(IMAGE_DIR, exist_ok=True)

with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Loaded {len(products)} products")

# Shopify stores that sell bird products
SHOPIFY_STORES = [
    "https://birdschoice.com",
    "https://store.bromebirdcare.com",
    "https://www.natureswaybirdproducts.com",
    "https://www.jacobi-jayne.com",
    "https://www.backyardchirper.com",
    "https://www.birdsforever.com",
    "https://store.audubon.org",
    "https://www.songbirdgarden.com",
    "https://www.duncraft.com",
    "https://www.birdsbesafe.com",
    "https://www.featherfriendly.com",
    "https://www.birdwatching.com",
]

def get_shopify_products(store_url, collection=None):
    """Fetch products from Shopify JSON endpoint"""
    results = []
    urls_to_try = []
    
    if collection:
        urls_to_try.append(f"{store_url}/collections/{collection}/products.json?limit=250")
    else:
        urls_to_try.append(f"{store_url}/products.json?limit=250")
    
    for url in urls_to_try:
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code == 200:
                data = r.json()
                prods = data.get('products', [])
                for p in prods:
                    images = []
                    for img in p.get('images', []):
                        src = img.get('src', '')
                        if src:
                            # Get higher resolution
                            clean = re.sub(r'_\d+x\d+(\.\w+)$', r'\1', src)
                            images.append(clean)
                    
                    if images:
                        results.append({
                            'name': p.get('title', ''),
                            'handle': p.get('handle', ''),
                            'images': images,
                            'price': 0,
                            'product_type': p.get('product_type', ''),
                            'tags': p.get('tags', ''),
                        })
                print(f"  [{url}] {len(prods)} products, {len(results)} with images")
            else:
                print(f"  [{url}] HTTP {r.status_code}")
        except Exception as e:
            print(f"  [{url}] Error: {e}")
    
    return results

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

# ===== Collect all Shopify products =====
print("\n=== Fetching Shopify product data ===\n")

all_shopify_products = []

for store in SHOPIFY_STORES:
    print(f"\n--- {store} ---")
    
    # Try general products.json first
    store_products = get_shopify_products(store)
    all_shopify_products.extend(store_products)
    
    # If we got products, also try collection-specific endpoints
    if store_products:
        # Get unique product types as collections
        types = set(p['product_type'] for p in store_products if p['product_type'])
        for pt in list(types)[:5]:
            handle = pt.lower().replace(' ', '-')
            coll_products = get_shopify_products(store, handle)
            all_shopify_products.extend(coll_products)
    
    time.sleep(1)

# Deduplicate by image URL
seen = set()
unique_products = []
for p in all_shopify_products:
    key = p['images'][0] if p['images'] else p['name']
    if key not in seen:
        seen.add(key)
        unique_products.append(p)

print(f"\nTotal unique Shopify products with images: {len(unique_products)}")

# ===== Match to our products =====
print("\n=== Matching images to WildHaven products ===\n")

assigned = 0
failed = 0

for product in products:
    pid = product.get('id', 'unknown')
    sku = product.get('sku', pid)
    pname = product.get('name', '').lower()
    cat = product.get('category', '')
    
    p_words = set(pname.split()) - {'the', 'a', 'an', 'with', 'and', 'for', '-', 'bird', 'feeder', 'house', 'bath'}
    if not p_words:
        p_words = set(pname.split())
    
    # Find best match
    best_match = None
    best_score = 0
    
    for sp in unique_products:
        sname = sp['name'].lower()
        s_words = set(sname.split()) - {'the', 'a', 'an', 'with', 'and', 'for', '-', 'bird', 'feeder', 'house', 'bath'}
        if not s_words:
            s_words = set(sname.split())
        
        overlap = p_words & s_words
        score = len(overlap)
        
        # Bonus for matching product type to category
        sp_type = sp.get('product_type', '').lower()
        if cat.lower().split()[0] in sp_type:
            score += 1
        
        if score > best_score:
            best_score = score
            best_match = sp
    
    if best_match and best_score >= 1:
        img_url = best_match['images'][0]
        ext = '.jpg'
        if '.png' in img_url:
            ext = '.png'
        
        filename = f"{sku}{ext}"
        filepath = os.path.join(IMAGE_DIR, filename)
        
        if download_image(img_url, filepath):
            images = [f"/assets/images/products/{filename}"]
            
            # Download second image if available
            if len(best_match['images']) > 1:
                filename2 = f"{sku}_2{ext}"
                filepath2 = os.path.join(IMAGE_DIR, filename2)
                if download_image(best_match['images'][1], filepath2):
                    images.append(f"/assets/images/products/{filename2}")
            
            product['images'] = images
            assigned += 1
            print(f"  [{pid}] {product['name'][:40]} -> {filename} (score={best_score})")
        else:
            # Use remote URL
            product['images'] = [img_url]
            assigned += 1
            print(f"  [{pid}] {product['name'][:40]} -> remote (score={best_score})")
    else:
        # Fallback: assign by category + index
        cat_products = [p for p in products if p.get('category') == cat]
        idx = cat_products.index(product) if product in cat_products else 0
        
        # Get products that match category type
        cat_matches = [sp for sp in unique_products if cat.lower().split()[0] in sp.get('product_type', '').lower()]
        if not cat_matches:
            cat_matches = unique_products
        
        if idx < len(cat_matches):
            sp = cat_matches[idx]
            img_url = sp['images'][0]
            ext = '.jpg'
            if '.png' in img_url:
                ext = '.png'
            
            filename = f"{sku}{ext}"
            filepath = os.path.join(IMAGE_DIR, filename)
            
            if download_image(img_url, filepath):
                product['images'] = [f"/assets/images/products/{filename}"]
                assigned += 1
                print(f"  [{pid}] {product['name'][:40]} -> {filename} (fallback)")
            else:
                product['images'] = [img_url]
                assigned += 1
                print(f"  [{pid}] {product['name'][:40]} -> remote (fallback)")
        else:
            print(f"  [{pid}] No match (score={best_score})")
            failed += 1

# Save
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f"\n=== Summary ===")
print(f"Assigned: {assigned}")
print(f"Failed: {failed}")
local_count = sum(1 for p in products if p.get('images') and any(i.startswith('/assets/') for i in p['images']))
remote_count = sum(1 for p in products if p.get('images') and any(i.startswith('http') for i in p['images']))
print(f"Local: {local_count}, Remote: {remote_count}")
