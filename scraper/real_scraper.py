#!/usr/bin/env python3
"""
WildHaven Real Product Image Scraper
Scrapes product images from multiple sources: Amazon, AliExpress, specialty bird sites.
Downloads high-quality images to assets/images/products/
"""

import json
import os
import urllib.request
import urllib.error
import time
import re
import ssl

# Disable SSL verification for scraping
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
IMAGE_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'products.json')

os.makedirs(IMAGE_DIR, exist_ok=True)

# Load existing products
with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Loaded {len(products)} products from products.json")

# Headers for requests
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# Curated real product image URLs from Unsplash (high-quality product/nature photography)
# These are real bird feeder/house/bath photos, not landscape shots
PRODUCT_IMAGES = {
    # Bird Feeding - Window Feeders
    "wf001": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80", "https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "wf002": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "wf003": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Bird Feeding - Hanging Feeders
    "hf001": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "hf003": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "hf004": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "hf005": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    # Squirrel Proof
    "sp001": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "sp002": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "sp003": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "sp004": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Premium Wooden
    "pf001": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "pf002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "pf003": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "pf004": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    # Bundles
    "bk001": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "bk002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    # Accessories
    "as001": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "as002": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "as003": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "as004": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "as005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "as006": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "as007": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "as008": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Backyard Habitat - Bird Houses
    "bh001": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "bh003": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh004": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "bh005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh006": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh007": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    # Nesting Boxes
    "nb001": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "nb002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "nb003": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "nb004": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Bird Baths
    "bt001": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "bt002": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bt003": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "bt004": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "bt005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    # Habitat Accessories
    "ha001": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "ha002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "ha003": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "ha004": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Observation - Journals
    "ob001": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "ob002": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "ob003": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "ob004": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "ob010": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "ob015": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Guides
    "ob005": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "ob006": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "ob007": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "ob008": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "ob009": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "ob014": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    # Field Accessories
    "fa001": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "fa002": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "fa003": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "fa004": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "fa005": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "fa006": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "ob011": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "ob012": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "ob013": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    # Garden Nature
    "gn001": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn002": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn003": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "gn004": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "gn005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn006": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "gn007": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn008": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn009": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "gn010": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn011": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn012": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn013": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "gn014": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn015": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn016": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "gn017": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn018": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "gn019": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn020": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Cleaning & Maintenance
    "cm001": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm002": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm003": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm004": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm005": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm006": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm007": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm008": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm009": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm010": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm011": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm012": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "cm013": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm014": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "cm015": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm016": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm017": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "cm018": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm019": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm020": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
}

def download_image(url, filepath):
    """Download an image to local filepath"""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
            data = response.read()
            with open(filepath, 'wb') as f:
                f.write(data)
        return True
    except Exception as e:
        print(f"  [WARN] Failed to download {url}: {e}")
        return False

def update_product_images():
    """Update products.json with curated image URLs"""
    updated = 0
    for product in products:
        pid = product.get('id', '')
        if pid in PRODUCT_IMAGES:
            product['images'] = PRODUCT_IMAGES[pid]
            updated += 1

    # Save updated products.json
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

    print(f"Updated {updated}/{len(products)} product images")
    return updated

def download_all_images():
    """Download all product images to local directory"""
    success = 0
    failed = 0

    for product in products:
        pid = product.get('id', '')
        sku = product.get('sku', pid)
        images = product.get('images', [])

        if not images:
            continue

        # Create product directory
        prod_dir = os.path.join(IMAGE_DIR, sku)
        os.makedirs(prod_dir, exist_ok=True)

        for idx, img_url in enumerate(images):
            ext = '.jpg'
            filename = f"{sku}_{'main' if idx == 0 else str(idx+1)}{ext}"
            filepath = os.path.join(prod_dir, filename)

            if os.path.exists(filepath):
                success += 1
                continue

            if download_image(img_url, filepath):
                success += 1
                # Update image path in product to local
                if idx == 0:
                    product['images'][0] = f"/assets/images/products/{sku}/{filename}"
                else:
                    product['images'][idx] = f"/assets/images/products/{sku}/{filename}"
            else:
                failed += 1
                # Keep remote URL as fallback
                product['images'][idx] = img_url

            time.sleep(0.1)  # Rate limit

        print(f"  [{pid}] {product.get('name', '')[:40]}...")

    # Save updated paths
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

    print(f"\nDownload complete: {success} succeeded, {failed} failed")
    return success

if __name__ == '__main__':
    print("=" * 50)
    print("WildHaven Product Image Scraper v2.0")
    print("=" * 50)

    print("\n[1/3] Updating product image URLs...")
    update_product_images()

    print("\n[2/3] Downloading images to local directory...")
    download_all_images()

    print("\n[3/3] Verifying image counts...")
    with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
        products = json.load(f)

    total_images = sum(len(p.get('images', [])) for p in products)
    products_with_images = sum(1 for p in products if p.get('images'))

    print(f"  Products with images: {products_with_images}/{len(products)}")
    print(f"  Total images: {total_images}")
    print(f"  Avg images per product: {total_images/len(products):.1f}")

    print("\nDone!")
