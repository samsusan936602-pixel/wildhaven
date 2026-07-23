#!/usr/bin/env python3
"""
WildHaven Image Fixer — Use Picsum Photos for reliable image loading.
Each product gets a unique seed for consistent but different images.
"""
import json
import os

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Updating images for {len(products)} products...")

# Category-based image themes for more relevant images
CATEGORY_SEEDS = {
    "Bird Feeding": ["birdfeeder", "bird", "garden", "nature", "wildlife"],
    "Backyard Habitat": ["garden", "tree", "nature", "forest", "wood"],
    "Observation": ["book", "journal", "nature", "binoculars", "field"],
    "Garden Nature": ["flower", "garden", "butterfly", "bee", "nature"],
    "Cleaning & Maintenance": ["clean", "tool", "brush", "garden", "storage"],
}

for product in products:
    pid = product.get('id', 'unknown')
    cat = product.get('category', 'Bird Feeding')
    seeds = CATEGORY_SEEDS.get(cat, ["nature"])
    
    # Generate 2 image URLs per product using picsum with seed
    seed1 = f"{pid}-{seeds[0]}"
    seed2 = f"{pid}-{seeds[1 % len(seeds)]}"
    
    product['images'] = [
        f"https://picsum.photos/seed/{seed1}/600/600",
        f"https://picsum.photos/seed/{seed2}/600/600"
    ]

# Save updated products.json
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f"Done! Updated {len(products)} products with reliable image URLs.")
print(f"Each product now has 2 images from picsum.photos (unique seed per product).")
