#!/usr/bin/env python3
"""
Strict dedup: remove ALL shared images from products.
If a product loses all images after removing shared ones, delete it.
Iterate until no duplicates remain.
"""
import json, os, hashlib
from collections import defaultdict

IMG_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

def hash_file(fpath):
    with open(fpath, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

# Rebuild file hashes from what's on disk now
file_hashes = {}
for fname in os.listdir(IMG_DIR):
    fpath = os.path.join(IMG_DIR, fname)
    if os.path.isfile(fpath):
        file_hashes[fname] = hash_file(fpath)

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Starting: {len(products)} products, {len(file_hashes)} image files")

for iteration in range(10):
    # Count usage of each image (by content hash for local, by URL for remote)
    local_usage = defaultdict(list)   # hash -> [product_ids]
    remote_usage = defaultdict(list)  # url -> [product_ids]

    for p in products:
        pid = p['id']
        for img in p.get('images', []):
            if img.startswith('/assets/'):
                fname = os.path.basename(img)
                if fname in file_hashes:
                    local_usage[file_hashes[fname]].append(pid)
            elif img.startswith('http') and 'cdn.shopify.com' in img:
                remote_usage[img].append(pid)

    # Find duplicates
    local_dups = {h: pids for h, pids in local_usage.items() if len(pids) > 1}
    remote_dups = {u: pids for u, pids in remote_usage.items() if len(pids) > 1}

    if not local_dups and not remote_dups:
        print(f"Iteration {iteration}: No duplicates found. Done!")
        break

    print(f"\nIteration {iteration}: {len(local_dups)} local dups, {len(remote_dups)} remote dups")

    # For each product, remove shared images (keep only unique ones)
    changed = False
    to_delete = []

    for p in products:
        pid = p['id']
        new_imgs = []

        for img in p.get('images', []):
            is_shared = False

            if img.startswith('/assets/'):
                fname = os.path.basename(img)
                if fname in file_hashes:
                    h = file_hashes[fname]
                    if len(local_usage[h]) > 1:
                        is_shared = True
            elif img.startswith('http') and 'cdn.shopify.com' in img:
                if len(remote_usage[img]) > 1:
                    is_shared = True

            if not is_shared:
                new_imgs.append(img)
            else:
                changed = True

        p['images'] = new_imgs

        if not new_imgs:
            to_delete.append(p)

    # Delete products with no images
    if to_delete:
        print(f"  Deleting {len(to_delete)} products with no unique images:")
        for p in to_delete:
            print(f"    DEL: {p['id']} {p['name'][:40]}")
            # Delete associated files
            for img in p.get('images', []):
                pass  # images already empty
            # Delete any old files for this SKU
            sku = p.get('sku', p['id'])
            for fname in list(file_hashes.keys()):
                if fname.startswith(sku):
                    fpath = os.path.join(IMG_DIR, fname)
                    if os.path.exists(fpath):
                        os.remove(fpath)
                        del file_hashes[fname]

        products = [p for p in products if p not in to_delete]

    if not changed and not to_delete:
        print("  No changes possible, breaking.")
        break

# Final cleanup: remove orphaned image files
referenced_files = set()
for p in products:
    for img in p.get('images', []):
        if img.startswith('/assets/'):
            referenced_files.add(os.path.basename(img))

removed_orphans = 0
for fname in list(file_hashes.keys()):
    if fname not in referenced_files:
        fpath = os.path.join(IMG_DIR, fname)
        if os.path.exists(fpath):
            os.remove(fpath)
            removed_orphans += 1

print(f"\nRemoved {removed_orphans} orphaned image files")

# Save
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

# Final stats
cats = defaultdict(int)
for p in products:
    cats[p['category']] += 1

print(f"\n=== FINAL ===")
print(f"Products: {len(products)}")
for k, v in sorted(cats.items()):
    print(f"  {k}: {v}")

total_imgs = sum(len(p.get('images', [])) for p in products)
print(f"Total image refs: {total_imgs}")

# Verify no duplicates
local_usage2 = defaultdict(int)
remote_usage2 = defaultdict(int)
for p in products:
    for img in p.get('images', []):
        if img.startswith('/assets/'):
            fname = os.path.basename(img)
            if fname in file_hashes:
                local_usage2[file_hashes[fname]] += 1
        elif img.startswith('http') and 'cdn.shopify.com' in img:
            remote_usage2[img] += 1

local_dups2 = {h:c for h,c in local_usage2.items() if c > 1}
remote_dups2 = {u:c for u,c in remote_usage2.items() if c > 1}
print(f"Remaining local duplicates: {len(local_dups2)}")
print(f"Remaining remote duplicates: {len(remote_dups2)}")

# Count products with 0 images
no_img = sum(1 for p in products if not p.get('images'))
print(f"Products with 0 images: {no_img}")
