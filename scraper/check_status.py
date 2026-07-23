#!/usr/bin/env python3
"""Quick status check for products.json"""
import json, os

with open('data/products.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

single = sum(1 for p in data if len(p.get('images', [])) == 1)
double = sum(1 for p in data if len(p.get('images', [])) >= 2)
local = sum(1 for p in data if any(i.startswith('/assets/') for i in p.get('images', [])))
remote = sum(1 for p in data if any(i.startswith('http') for i in p.get('images', [])))
no_desc = sum(1 for p in data if not p.get('description'))
no_specs = sum(1 for p in data if not p.get('specs'))
no_price = sum(1 for p in data if not p.get('price'))

img_dir = 'assets/images/products'
img_count = len([f for f in os.listdir(img_dir) if os.path.isfile(os.path.join(img_dir, f))]) if os.path.exists(img_dir) else 0

print(f"Total products: {len(data)}")
print(f"Products with 1 image: {single}")
print(f"Products with 2+ images: {double}")
print(f"Local image refs: {local}")
print(f"Remote image refs: {remote}")
print(f"Image files on disk: {img_count}")
print(f"Missing description: {no_desc}")
print(f"Missing specs: {no_specs}")
print(f"Missing price: {no_price}")

# Show 3 samples
for p in data[:3]:
    imgs = p.get('images', [])
    print(f"  {p['id']}: {p['name'][:35]} | {len(imgs)} imgs | {imgs[0][:50]}")
