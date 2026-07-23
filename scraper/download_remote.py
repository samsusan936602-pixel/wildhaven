#!/usr/bin/env python3
"""Fast batch download of Shopify CDN images to local."""
import json, requests, os, sys

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
IMAGE_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

downloaded = 0
failed = 0
for p in products:
    sku = p.get('sku', p.get('id', 'unknown'))
    new_imgs = []
    for idx, img in enumerate(p.get('images', [])):
        if img.startswith('http') and ('cdn.shopify.com' in img or 'shopify' in img):
            ext = '.png' if '.png' in img.lower() else '.jpg'
            suffix = '' if idx == 0 else f'_{idx+1}'
            filename = f'{sku}{suffix}{ext}'
            filepath = os.path.join(IMAGE_DIR, filename)
            if os.path.exists(filepath) and os.path.getsize(filepath) > 3000:
                new_imgs.append(f'/assets/images/products/{filename}')
                continue
            try:
                r = requests.get(img, headers=HEADERS, timeout=8, stream=True)
                if r.status_code == 200 and len(r.content) > 3000:
                    with open(filepath, 'wb') as f2:
                        f2.write(r.content)
                    downloaded += 1
                    new_imgs.append(f'/assets/images/products/{filename}')
                    print(f'  OK: {filename}')
                else:
                    new_imgs.append(img)
                    failed += 1
            except:
                new_imgs.append(img)
                failed += 1
        else:
            new_imgs.append(img)
    p['images'] = new_imgs

with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

local = sum(1 for p in products if any(i.startswith('/assets/') for i in p.get('images',[])))
print(f'\nDownloaded: {downloaded}, Failed: {failed}')
print(f'Products with local images: {local}/{len(products)}')
