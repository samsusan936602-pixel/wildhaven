#!/usr/bin/env python3
"""
WildHaven Image Scraper v4 — DuckDuckGo Image Search
Searches each product name on DuckDuckGo Images, downloads unique real product photo.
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
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
}

BASE_DIR = os.path.join(os.path.dirname(__file__), '..')
OUTPUT_FILE = os.path.join(BASE_DIR, 'data', 'products.json')
IMAGE_DIR = os.path.join(BASE_DIR, 'assets', 'images', 'products')
os.makedirs(IMAGE_DIR, exist_ok=True)

with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Loaded {len(products)} products")

def search_ddg_images(query, count=3):
    """Search DuckDuckGo images and return image URLs"""
    results = []
    encoded = urllib.parse.quote(query)
    url = f"https://duckduckgo.com/?q={encoded}&iax=images&ia=images"
    
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return results
        
        # DDG embeds image URLs in the page
        # Try to find image URLs in the HTML
        soup = BeautifulSoup(r.text, 'html.parser')
        
        # Method 1: Find img tags with class related to results
        for img in soup.find_all('img'):
            src = img.get('src', '')
            alt = img.get('alt', '')
            if src and ('duckduckgo' in src or 'external' in src) and alt:
                # Convert DDG redirect to direct URL
                results.append(src)
                if len(results) >= count:
                    return results
        
        # Method 2: Find JSON data in script tags
        scripts = soup.find_all('script')
        for script in scripts:
            text = script.string or ''
            # Look for image URLs in JSON
            urls = re.findall(r'https?://[^"\'\s]+\.(?:jpg|jpeg|png|webp)', text, re.I)
            for u in urls:
                if 'duckduckgo' not in u and 'logo' not in u.lower():
                    results.append(u)
                    if len(results) >= count:
                        return results
    except Exception as e:
        print(f"  DDG search error: {e}")
    
    return results

def search_bing_images(query, count=3):
    """Search Bing images and return image URLs"""
    results = []
    encoded = urllib.parse.quote(query)
    url = f"https://www.bing.com/images/search?q={encoded}&form=HDRSC2"
    
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return results
        
        soup = BeautifulSoup(r.text, 'html.parser')
        
        # Bing image results have img tags with src or data-src
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src') or ''
            if src and src.startswith('http') and 'bing.com' not in src and 'murl' not in src:
                if any(ext in src.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']):
                    results.append(src)
                    if len(results) >= count:
                        return results
            
            # Bing sometimes has murl in the attributes
            murl = img.get('data-murl') or ''
            if murl and murl.startswith('http'):
                results.append(murl)
                if len(results) >= count:
                    return results
        
        # Also check for data attributes in anchors
        for a in soup.find_all('a'):
            m = a.get('m', '')
            if m:
                urls = re.findall(r'"murl":"(https?://[^"]+)"', m)
                for u in urls:
                    results.append(u)
                    if len(results) >= count:
                        return results
    except Exception as e:
        print(f"  Bing search error: {e}")
    
    return results

def download_image(url, filepath):
    """Download image to local file"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=12, stream=True)
        if r.status_code == 200 and len(r.content) > 2000:
            with open(filepath, 'wb') as f:
                for chunk in r.iter_content(1024):
                    f.write(chunk)
            return True
    except:
        pass
    return False

# ===== Main =====
print("\n=== Scraping real product images ===\n")

assigned = 0
failed = 0

for i, product in enumerate(products):
    pid = product.get('id', 'unknown')
    sku = product.get('sku', pid)
    name = product.get('name', '')
    cat = product.get('category', '')
    
    # Build search query
    query = f"{name} bird"
    
    print(f"[{i+1}/{len(products)}] {name[:50]}...", end=" ")
    
    # Try Bing first (more reliable for image search)
    img_urls = search_bing_images(query, count=5)
    
    if not img_urls:
        # Fallback to DuckDuckGo
        img_urls = search_ddg_images(query, count=5)
    
    if not img_urls:
        print("NO RESULTS")
        failed += 1
        time.sleep(0.5)
        continue
    
    # Try each URL until one downloads successfully
    downloaded = False
    for idx, img_url in enumerate(img_urls[:3]):
        ext = '.jpg'
        if '.png' in img_url.lower():
            ext = '.png'
        elif '.webp' in img_url.lower():
            ext = '.webp'
        
        suffix = '' if idx == 0 else f'_{idx+1}'
        filename = f"{sku}{suffix}{ext}"
        filepath = os.path.join(IMAGE_DIR, filename)
        
        if download_image(img_url, filepath):
            if 'images' not in product:
                product['images'] = []
            if idx == 0:
                product['images'] = [f"/assets/images/products/{filename}"]
            else:
                product['images'].append(f"/assets/images/products/{filename}")
            downloaded = True
            if idx == 0:
                break  # First image is enough, move to next product
    
    if downloaded:
        assigned += 1
        print("OK")
    else:
        print("DOWNLOAD FAILED")
        failed += 1
    
    # Save progress every 10 products
    if (i + 1) % 10 == 0:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        print(f"  [Progress saved: {assigned} assigned, {failed} failed]")
    
    time.sleep(0.5)  # Rate limit

# Final save
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f"\n=== Final Summary ===")
print(f"Assigned: {assigned}")
print(f"Failed: {failed}")
print(f"Total: {len(products)}")

# Count local images
local_count = sum(1 for p in products if p.get('images') and any(img.startswith('/assets/') for img in p['images']))
print(f"Products with local images: {local_count}")
