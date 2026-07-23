#!/usr/bin/env python3
"""
Fetch NEW unique images for deleted Bird Feeding products.
Uses Shopify stores that weren't fully exploited yet.
"""
import json, os, requests, hashlib
from collections import defaultdict

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
IMG_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.json')

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

# Get all existing image hashes to avoid duplicates
existing_hashes = set()
existing_urls = set()
for fname in os.listdir(IMG_DIR):
    fpath = os.path.join(IMG_DIR, fname)
    if os.path.isfile(fpath):
        with open(fpath, 'rb') as f2:
            existing_hashes.add(hashlib.md5(f2.read()).hexdigest())

for p in products:
    for img in p.get('images', []):
        existing_urls.add(img)
        if img.startswith('/assets/'):
            existing_urls.add(os.path.basename(img))

print(f"Existing products: {len(products)}")
print(f"Existing image hashes: {len(existing_hashes)}")
print(f"Existing image URLs: {len(existing_urls)}")

# Deleted products to restore with new unique images
DELETED_PRODUCTS = [
    {"id":"wf001","sku":"WH-WF-001","name":"Crystal Window Bird Feeder","category":"Bird Feeding","categorySlug":"bird-feeding","subcategory":"Window Feeders","subcategorySlug":"window-feeders","price":39.99,"oldPrice":49.99,"rating":4.8,"reviewCount":342,"badge":"Best Seller","description":"Watch birds up close with our crystal-clear window feeder. Heavy-duty suction cups keep it securely attached. Perfect for beginners and kids.","specs":{"Material":"Acrylic","Capacity":"2 cups","Mounting":"Suction cup","Dimensions":"8 x 6 x 4 inches"}},
    {"id":"wf002","sku":"WH-WF-002","name":"Pro Window Feeder with Perch","category":"Bird Feeding","categorySlug":"bird-feeding","subcategory":"Window Feeders","subcategorySlug":"window-feeders","price":49.99,"rating":4.7,"reviewCount":218,"description":"Premium window feeder with extended perch for larger birds. Includes drainage holes and easy-fill tray.","specs":{"Material":"Polycarbonate","Capacity":"3 cups","Mounting":"Suction cup","Dimensions":"10 x 7 x 5 inches"}},
    {"id":"hf005","sku":"WH-HF-005","name":"Hopper Feeder with Roof","category":"Bird Feeding","categorySlug":"bird-feeding","subcategory":"Hanging Feeders","subcategorySlug":"hanging-feeders","price":69.99,"rating":4.8,"reviewCount":312,"badge":"Best Seller","description":"Large capacity hopper feeder with protective roof. Holds up to 8 cups of seed. Cedar construction.","specs":{"Material":"Cedar","Capacity":"8 cups","Mounting":"Hanging or post","Dimensions":"14 x 10 x 12 inches"}},
    {"id":"sp001","sku":"WH-SP-001","name":"Squirrel-Proof Caged Feeder","category":"Bird Feeding","categorySlug":"bird-feeding","subcategory":"Squirrel Proof","subcategorySlug":"squirrel-proof","price":89.99,"oldPrice":109.99,"rating":4.9,"reviewCount":524,"badge":"Best Seller","description":"The ultimate squirrel-proof feeder! Weight-activated cage keeps squirrels and large birds out while songbirds feed freely.","specs":{"Material":"Metal cage + Polycarbonate","Capacity":"5 cups","Mounting":"Hanging","Dimensions":"15 x 15 x 10 inches"}},
    {"id":"sp002","sku":"WH-SP-002","name":"Squirrel-Proof Tube Feeder","category":"Bird Feeding","categorySlug":"bird-feeding","subcategory":"Squirrel Proof","subcategorySlug":"squirrel-proof","price":69.99,"rating":4.7,"reviewCount":298,"description":"Spring-loaded perch closes feeding ports when squirrels land. Durable all-metal construction.","specs":{"Material":"Metal","Capacity":"4 cups","Mounting":"Hanging","Dimensions":"14 x 8 x 8 inches"}},
    {"id":"sp003","sku":"WH-SP-003","name":"Weight-Activated Hopper Feeder","category":"Bird Feeding","categorySlug":"bird-feeding","subcategory":"Squirrel Proof","subcategorySlug":"squirrel-proof","price":129.99,"rating":4.8,"reviewCount":187,"description":"Adjustable weight settings let you choose which birds can feed. Squirrels are shut out automatically.","specs":{"Material":"Metal + Polycarbonate","Capacity":"10 cups","Mounting":"Post mount","Dimensions":"18 x 12 x 14 inches"}},
    {"id":"pf002","sku":"WH-PF-002","name":"Rustic Wooden Hopper Feeder","category":"Bird Feeding","categorySlug":"bird-feeding","subcategory":"Premium Wooden","subcategorySlug":"premium-wooden","price":84.99,"rating":4.7,"reviewCount":234,"description":"Rustic charm meets functionality. Cedar hopper feeder with natural bark trim and metal roof.","specs":{"Material":"Cedar + Metal roof","Capacity":"8 cups","Mounting":"Post mount","Dimensions":"15 x 11 x 13 inches"}},
]

# Fetch ALL products from Shopify stores to find unused images
STORES = [
    "https://birdschoice.com",
    "https://store.bromebirdcare.com",
    "https://www.duncraft.com",
    "https://thebirdhousechick.com",
    "https://www.birdsbesafe.com",
    "https://www.featherfriendly.com",
]

all_shopify_items = []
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
                if imgs:
                    all_shopify_items.append({
                        'name': p.get('title', ''),
                        'type': p.get('product_type', ''),
                        'images': imgs,
                    })
    except:
        pass

print(f"Shopify items available: {len(all_shopify_items)}")

# For each deleted product, find a unique image
restored = 0
for dp in DELETED_PRODUCTS:
    sku = dp['sku']
    pname = dp['name'].lower()
    p_words = set(pname.split()) - {'the','a','an','with','and','for','-','bird'}
    
    # Sort by match score
    scored = []
    for item in all_shopify_items:
        s_words = set(item['name'].lower().split()) - {'the','a','an','with','and','for','-','bird'}
        score = len(p_words & s_words)
        # Check if any image is NOT already used
        for img_url in item['images']:
            if img_url not in existing_urls:
                scored.append((score, img_url, item['name']))
    
    scored.sort(key=lambda x: -x[0])
    
    if scored:
        best_score, best_url, best_name = scored[0]
        
        # Download and check hash
        try:
            r = requests.get(best_url, headers=HEADERS, timeout=10, stream=True)
            if r.status_code == 200 and len(r.content) > 3000:
                content = r.content
                h = hashlib.md5(content).hexdigest()
                
                if h not in existing_hashes:
                    ext = '.png' if '.png' in best_url.lower() else '.jpg'
                    fname = f"{sku}{ext}"
                    fpath = os.path.join(IMG_DIR, fname)
                    with open(fpath, 'wb') as f2:
                        f2.write(content)
                    
                    dp['images'] = [f'/assets/images/products/{fname}']
                    existing_hashes.add(h)
                    existing_urls.add(f'/assets/images/products/{fname}')
                    
                    # Try to get second image
                    if len(scored) > 1:
                        score2, url2, name2 = scored[1]
                        if url2 not in existing_urls:
                            r2 = requests.get(url2, headers=HEADERS, timeout=8, stream=True)
                            if r2.status_code == 200 and len(r2.content) > 3000:
                                h2 = hashlib.md5(r2.content).hexdigest()
                                if h2 not in existing_hashes:
                                    fname2 = f"{sku}_2{ext}"
                                    fpath2 = os.path.join(IMG_DIR, fname2)
                                    with open(fpath2, 'wb') as f3:
                                        f3.write(r2.content)
                                    dp['images'].append(f'/assets/images/products/{fname2}')
                                    existing_hashes.add(h2)
                    
                    products.append(dp)
                    restored += 1
                    print(f"  RESTORED: {sku} {dp['name'][:35]} -> {fname} (score={best_score}, from '{best_name[:30]}')")
                else:
                    print(f"  SKIP: {sku} - best image is duplicate content")
            else:
                print(f"  SKIP: {sku} - download failed (HTTP {r.status_code})")
        except Exception as e:
            print(f"  SKIP: {sku} - error: {e}")
    else:
        print(f"  SKIP: {sku} - no unused images found")

# Save
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

# Final stats
from collections import Counter
cats = Counter(p['category'] for p in products)
print(f"\n=== FINAL ===")
print(f"Total products: {len(products)}")
for k, v in sorted(cats.items()):
    print(f"  {k}: {v}")
print(f"Restored: {restored}")
