#!/usr/bin/env python3
"""Download CDN images in small batches with timeout protection."""
import json, os, requests, sys, hashlib

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
IMG_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

# Get batch params
batch_start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
batch_size = int(sys.argv[2]) if len(sys.argv) > 2 else 10

# Collect all CDN images that need downloading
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

batch = to_download[batch_start:batch_start + batch_size]
print(f'Batch {batch_start}-{batch_start + len(batch)} of {len(to_download)} total')

downloaded = 0
failed = 0
for p, sku, idx, img, fname, fpath in batch:
    clean = img.replace('{width}x', '600')
    try:
        r = requests.get(clean, headers=HEADERS, timeout=8, stream=True)
        if r.status_code == 200 and len(r.content) > 3000:
            with open(fpath, 'wb') as f2:
                f2.write(r.content)
            downloaded += 1
            # Update JSON path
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

local = sum(1 for p in products if any(i.startswith('/assets/') for i in p.get('images', [])))
cdn = sum(1 for p in products if any('cdn.shopify.com' in i for i in p.get('images', [])))
print(f'\nDownloaded: {downloaded}, Failed: {failed}')
print(f'Local: {local}, CDN: {cdn}')
print(f'Remaining to download: {len(to_download) - batch_start - len(batch)}')
