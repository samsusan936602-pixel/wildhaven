#!/usr/bin/env python3
"""Fix {width}x in Shopify URLs and download in small batches."""
import json, requests, os, sys

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
IMG_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')
os.makedirs(IMG_DIR, exist_ok=True)

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

# Step 1: Fix all {width}x placeholders
for p in products:
    p['images'] = [img.replace('{width}x', '600') if '{width}' in img else img for img in p.get('images', [])]

# Step 2: Download Shopify CDN images in batches of 20
batch_size = 20
start = int(sys.argv[1]) if len(sys.argv) > 1 else 0

to_download = []
for p in products:
    sku = p.get('sku', p.get('id', ''))
    for idx, img in enumerate(p.get('images', [])):
        if 'cdn.shopify.com' in img:
            ext = '.png' if '.png' in img.lower() else '.jpg'
            suffix = '' if idx == 0 else '_' + str(idx + 1)
            fname = sku + suffix + ext
            fpath = os.path.join(IMG_DIR, fname)
            if not (os.path.exists(fpath) and os.path.getsize(fpath) > 3000):
                to_download.append((p, sku, idx, img, fname, fpath))

batch = to_download[start:start + batch_size]
print(f'Batch {start}-{start + len(batch)} of {len(to_download)} total to download')

downloaded = 0
failed = 0
for p, sku, idx, img, fname, fpath in batch:
    try:
        r = requests.get(img, headers=HEADERS, timeout=8, stream=True)
        if r.status_code == 200 and len(r.content) > 3000:
            with open(fpath, 'wb') as f2:
                f2.write(r.content)
            downloaded += 1
            # Update path
            local_path = '/assets/images/products/' + fname
            if idx < len(p['images']):
                p['images'][idx] = local_path
            print(f'  OK: {fname}')
        else:
            print(f'  FAIL {r.status_code}: {fname}')
            failed += 1
    except Exception as e:
        print(f'  ERR: {fname} - {e}')
        failed += 1

# Save
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f'\nDownloaded: {downloaded}, Failed: {failed}')
local = sum(1 for p in products if any(i.startswith('/assets/') for i in p.get('images', [])))
shopify = sum(1 for p in products if any('cdn.shopify.com' in i for i in p.get('images', [])))
print(f'Local: {local}, ShopifyCDN: {shopify}')
