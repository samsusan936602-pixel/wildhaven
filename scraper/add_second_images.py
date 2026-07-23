#!/usr/bin/env python3
"""Add second image to all products from Shopify CDN backup."""
import json, os, requests

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
IMG_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

# Re-fetch Shopify products for second images
STORES = [
    "https://birdschoice.com",
    "https://store.bromebirdcare.com",
    "https://www.duncraft.com",
    "https://thebirdhousechick.com",
    "https://www.birdsbesafe.com",
    "https://www.featherfriendly.com",
]

all_items = []
for store in STORES:
    try:
        r = requests.get(f"{store}/products.json?limit=250", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            for p in r.json().get('products', []):
                imgs = []
                for img in p.get('images', []):
                    src = img.get('src', '').replace('{width}x', '600')
                    if src:
                        imgs.append(src)
                if len(imgs) >= 2:
                    all_items.append({'name': p['title'], 'images': imgs})
    except:
        pass

print(f"Shopify items with 2+ images: {len(all_items)}")

# Assign second image to products that only have 1
added = 0
for p in products:
    if len(p.get('images', [])) >= 2:
        continue
    
    sku = p.get('sku', p.get('id', ''))
    pname = p.get('name', '').lower()
    p_words = set(pname.split()) - {'the','a','an','with','and','for','-','bird'}
    
    best = None
    best_score = 0
    for item in all_items:
        s_words = set(item['name'].lower().split()) - {'the','a','an','with','and','for','-','bird'}
        score = len(p_words & s_words)
        if score > best_score:
            best_score = score
            best = item
    
    if best and best_score >= 1 and len(best['images']) >= 2:
        img2_url = best['images'][1]
        ext = '.png' if '.png' in img2_url.lower() else '.jpg'
        fname = f"{sku}_2{ext}"
        fpath = os.path.join(IMG_DIR, fname)
        
        if os.path.exists(fpath) and os.path.getsize(fpath) > 3000:
            p['images'].append(f'/assets/images/products/{fname}')
            added += 1
        else:
            try:
                r = requests.get(img2_url, headers=HEADERS, timeout=8, stream=True)
                if r.status_code == 200 and len(r.content) > 3000:
                    with open(fpath, 'wb') as f2:
                        f2.write(r.content)
                    p['images'].append(f'/assets/images/products/{fname}')
                    added += 1
                else:
                    p['images'].append(img2_url)
                    added += 1
            except:
                p['images'].append(img2_url)
                added += 1
    elif best and len(best['images']) >= 2:
        # Fallback: use second image even with low score
        img2_url = best['images'][1]
        ext = '.png' if '.png' in img2_url.lower() else '.jpg'
        fname = f"{sku}_2{ext}"
        fpath = os.path.join(IMG_DIR, fname)
        
        if os.path.exists(fpath) and os.path.getsize(fpath) > 3000:
            p['images'].append(f'/assets/images/products/{fname}')
            added += 1
        else:
            try:
                r = requests.get(img2_url, headers=HEADERS, timeout=8, stream=True)
                if r.status_code == 200 and len(r.content) > 3000:
                    with open(fpath, 'wb') as f2:
                        f2.write(r.content)
                    p['images'].append(f'/assets/images/products/{fname}')
                    added += 1
                else:
                    p['images'].append(img2_url)
                    added += 1
            except:
                p['images'].append(img2_url)
                added += 1

with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

single = sum(1 for p in products if len(p.get('images',[])) == 1)
double = sum(1 for p in products if len(p.get('images',[])) >= 2)
print(f"Added second images: {added}")
print(f"Products with 1 image: {single}")
print(f"Products with 2+ images: {double}")
