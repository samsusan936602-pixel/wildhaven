#!/usr/bin/env python3
"""
Remove products with duplicate images.
Rule: each product must have at least 1 unique image (not shared with any other product).
Products where ALL images are shared duplicates -> DELETE.
"""
import json, os, hashlib
from collections import defaultdict

IMG_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

# Hash all local image files
def hash_file(fpath):
    with open(fpath, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

file_hashes = {}  # filename -> hash
hash_to_files = defaultdict(list)  # hash -> [filenames]

for fname in os.listdir(IMG_DIR):
    fpath = os.path.join(IMG_DIR, fname)
    if os.path.isfile(fpath):
        h = hash_file(fpath)
        file_hashes[fname] = h
        hash_to_files[h].append(fname)

print(f"Image files on disk: {len(file_hashes)}")
print(f"Unique content hashes: {len(hash_to_files)}")

# Load products
with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Products before: {len(products)}")

# For each product, determine image hashes
product_img_hashes = {}  # product_id -> set of hashes (for local images)
product_has_remote = {}  # product_id -> bool (has remote Shopify CDN images)

for p in products:
    pid = p['id']
    hashes = set()
    has_remote = False
    for img in p.get('images', []):
        if img.startswith('/assets/'):
            fname = os.path.basename(img)
            if fname in file_hashes:
                h = file_hashes[fname]
                hashes.add(h)
        elif img.startswith('http') and 'cdn.shopify.com' in img:
            has_remote = True
        elif img.startswith('http'):
            has_remote = True
    product_img_hashes[pid] = hashes
    product_has_remote[pid] = has_remote

# Count how many products use each hash
hash_usage = defaultdict(int)
for pid, hashes in product_img_hashes.items():
    for h in hashes:
        hash_usage[h] += 1

# Also check remote URLs for duplicates
remote_urls = defaultdict(list)
for p in products:
    for img in p.get('images', []):
        if img.startswith('http') and 'cdn.shopify.com' in img:
            remote_urls[img].append(p['id'])

# A product is "unique" if:
# 1. It has at least 1 local image whose hash is used by NO other product, OR
# 2. It has at least 1 remote Shopify URL that is used by NO other product

products_to_keep = []
products_to_delete = []

for p in products:
    pid = p['id']
    keep = False
    
    # Check local images
    for h in product_img_hashes.get(pid, set()):
        if hash_usage[h] == 1:
            keep = True
            break
    
    # Check remote images
    if not keep:
        for img in p.get('images', []):
            if img.startswith('http') and 'cdn.shopify.com' in img:
                if len(remote_urls[img]) == 1:
                    keep = True
                    break
    
    if keep:
        products_to_keep.append(p)
    else:
        products_to_delete.append(p)
        # Delete associated local files
        for img in p.get('images', []):
            if img.startswith('/assets/'):
                fname = os.path.basename(img)
                fpath = os.path.join(IMG_DIR, fname)
                if os.path.exists(fpath):
                    os.remove(fpath)
                    print(f"  Deleted file: {fname}")

print(f"\nProducts to keep: {len(products_to_keep)}")
print(f"Products to delete: {len(products_to_delete)}")

# For deleted products, print which ones
for p in products_to_delete:
    print(f"  DEL: {p['id']} {p['name'][:40]}")

# Save filtered products
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products_to_keep, f, indent=2, ensure_ascii=False)

# Stats by category
cats = defaultdict(int)
for p in products_to_keep:
    cats[p['category']] += 1
print(f"\nRemaining by category:")
for k, v in sorted(cats.items()):
    print(f"  {k}: {v}")

# Count remaining images
total_imgs = sum(len(p.get('images', [])) for p in products_to_keep)
print(f"Total image refs: {total_imgs}")

# Verify no duplicates remain among kept products
kept_hashes = defaultdict(int)
kept_remotes = defaultdict(int)
for p in products_to_keep:
    for img in p.get('images', []):
        if img.startswith('/assets/'):
            fname = os.path.basename(img)
            if fname in file_hashes:
                kept_hashes[file_hashes[fname]] += 1
        elif img.startswith('http') and 'cdn.shopify.com' in img:
            kept_remotes[img] += 1

local_dupes = {h:c for h,c in kept_hashes.items() if c > 1}
remote_dupes = {u:c for u,c in kept_remotes.items() if c > 1}
print(f"\nDuplicate check on kept products:")
print(f"  Local image duplicates: {len(local_dupes)}")
print(f"  Remote URL duplicates: {len(remote_dupes)}")
if local_dupes:
    for h, c in sorted(local_dupes.items(), key=lambda x: -x[1])[:10]:
        print(f"    {h[:12]} -> {c} uses")
if remote_dupes:
    for u, c in sorted(remote_dupes.items(), key=lambda x: -x[1])[:10]:
        print(f"    {u[:60]} -> {c} uses")
