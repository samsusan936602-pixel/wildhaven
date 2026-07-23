#!/usr/bin/env python3
"""Download all remaining remote Shopify CDN images to local."""
import json, requests, os

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
IMG_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')
os.makedirs(IMG_DIR, exist_ok=True)

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

downloaded = 0
failed = 0
for p in products:
    sku = p.get('sku', p.get('id', ''))
    new_imgs = []
    for idx, img in enumerate(p.get('images', [])):
        if img.startswith('http') and 'cdn.shopify.com' in img:
            clean = img.replace('{width}x', '600')
            ext = '.png' if '.png' in clean.lower() else '.jpg'
            suffix = '' if idx == 0 else '_' + str(idx + 1)
            fname = sku + suffix + ext
            fpath = os.path.join(IMG_DIR, fname)
            if os.path.exists(fpath) and os.path.getsize(fpath) > 3000:
                new_imgs.append('/assets/images/products/' + fname)
                continue
            try:
                r = requests.get(clean, headers=HEADERS, timeout=10, stream=True)
                if r.status_code == 200 and len(r.content) > 3000:
                    with open(fpath, 'wb') as f2:
                        f2.write(r.content)
                    downloaded += 1
                    new_imgs.append('/assets/images/products/' + fname)
                else:
                    new_imgs.append(clean)
                    failed += 1
            except Exception:
                new_imgs.append(clean)
                failed += 1
        else:
            new_imgs.append(img)
    p['images'] = new_imgs

with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

local = sum(1 for p in products if any(i.startswith('/assets/') for i in p.get('images', [])))
shopify = sum(1 for p in products if any('cdn.shopify.com' in i for i in p.get('images', [])))
unsplash = sum(1 for p in products if any('unsplash' in i for i in p.get('images', [])))
print('Downloaded:', downloaded, 'Failed:', failed)
print('Local:', local, 'ShopifyCDN:', shopify, 'Unsplash:', unsplash)
