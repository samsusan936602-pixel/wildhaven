#!/usr/bin/env python3
"""
Final scraper: fetch /products.json from many Shopify bird/nature stores.
Fast, targeted, downloads images locally.
"""
import json, requests, os, re, time

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json',
}

BASE = os.path.join(os.path.dirname(__file__), '..')
OUTPUT = os.path.join(BASE, 'data', 'products.json')
IMG_DIR = os.path.join(BASE, 'assets', 'images', 'products')
os.makedirs(IMG_DIR, exist_ok=True)

with open(OUTPUT, 'r', encoding='utf-8') as f:
    products = json.load(f)

# Shopify stores - bird/garden/nature product sellers
STORES = [
    "https://birdschoice.com",
    "https://store.bromebirdcare.com",
    "https://www.backyardchirper.com",
    "https://www.birdsbesafe.com",
    "https://www.featherfriendly.com",
    "https://gobiestudio.com",
    "https://hummingbirdcentral.com",
    "https://www.birdwatching.com",
    "https://www.duncraft.com",
    "https://www.birdfooddepot.com",
    "https://kettle-and-moor.myshopify.com",
    "https://thebirdhousechick.com",
    "https://www.nature-niche.com",
    "https://goldcrestwildlife.com",
    "https://birdspokes.com",
    "https://towel-net.myshopify.com",
    "https://ethicalbean.com",
    "https://billsbirdfood.com",
    "https://www.birdsbury.com",
    "https://www.talking-birds.co.uk",
    "https://birdhousehabitat.com",
    "https://www.amishcountrygazebos.com",
    "https://gardenhousecalls.com",
    "https://the-window-garden.myshopify.com",
    "https://shop.audubon.org",
    "https://www.fleetfarm.com",
    "https://www.gardeners.com",
    "https://www.naturehills.com",
]

print(f"Loaded {len(products)} products")

# Collect all Shopify products
all_items = []
for store in STORES:
    url = f"{store}/products.json?limit=250&page=1"
    try:
        r = requests.get(url, headers=HEADERS, timeout=8)
        if r.status_code == 200:
            data = r.json()
            prods = data.get('products', [])
            for p in prods:
                imgs = []
                for img in p.get('images', []):
                    src = img.get('src', '')
                    if src:
                        clean = re.sub(r'\{width\}x', '600', src)
                        imgs.append(clean)
                if imgs:
                    all_items.append({
                        'name': p.get('title', ''),
                        'type': p.get('product_type', ''),
                        'tags': p.get('tags', ''),
                        'images': imgs,
                    })
            print(f"  {store}: {len(prods)} products")
        else:
            pass  # silent skip
    except:
        pass
    time.sleep(0.3)

print(f"\nTotal Shopify items collected: {len(all_items)}")

# Category keywords for matching
CAT_KEYWORDS = {
    'Bird Feeding': ['feeder', 'seed', 'suet', 'nectar', 'squirrel', 'feed', 'bird food'],
    'Backyard Habitat': ['house', 'nesting', 'bath', 'bird bath', 'habitat', 'roosting', 'nest box'],
    'Observation': ['journal', 'guide', 'book', 'notebook', 'binocular', 'field', 'observation', 'log'],
    'Garden Nature': ['butterfly', 'bee', 'pollinator', 'garden', 'wind chime', 'solar', 'bat', 'toad', 'ladybug'],
    'Cleaning & Maintenance': ['clean', 'brush', 'storage', 'replacement', 'maintenance', 'scoop', 'container'],
}

def match_score(pname, sname, ptype, category):
    """Calculate match score between product name and shopify item"""
    pl = pname.lower()
    sl = sname.lower()
    score = 0
    p_words = set(pl.split()) - {'the','a','an','with','and','for','-','bird'}
    s_words = set(sl.split()) - {'the','a','an','with','and','for','-','bird'}
    score = len(p_words & s_words) * 2
    
    # Category keyword match
    cat_kws = CAT_KEYWORDS.get(category, [])
    for kw in cat_kws:
        if kw in sl:
            score += 1
        if kw in ptype.lower():
            score += 1
    
    return score

# Assign images
assigned = 0
used_images = set()

for product in products:
    sku = product.get('sku', product.get('id', 'unknown'))
    pname = product.get('name', '')
    cat = product.get('category', '')
    
    # Skip if already has local image
    current_imgs = product.get('images', [])
    if any(i.startswith('/assets/') for i in current_imgs):
        assigned += 1
        continue
    
    # Find best match
    best = None
    best_score = 0
    for item in all_items:
        # Skip if image already used
        if item['images'][0] in used_images:
            continue
        score = match_score(pname, item['name'], item['type'], cat)
        if score > best_score:
            best_score = score
            best = item
    
    if best and best_score >= 2:
        img_url = best['images'][0]
        used_images.add(img_url)
        
        ext = '.png' if '.png' in img_url.lower() else '.jpg'
        fname = f"{sku}{ext}"
        fpath = os.path.join(IMG_DIR, fname)
        
        try:
            r = requests.get(img_url, headers=HEADERS, timeout=8, stream=True)
            if r.status_code == 200 and len(r.content) > 3000:
                with open(fpath, 'wb') as f2:
                    f2.write(r.content)
                product['images'] = [f'/assets/images/products/{fname}']
                
                # Second image
                if len(best['images']) > 1:
                    img2 = best['images'][1]
                    used_images.add(img2)
                    fname2 = f'{sku}_2{ext}'
                    fpath2 = os.path.join(IMG_DIR, fname2)
                    r2 = requests.get(img2, headers=HEADERS, timeout=8, stream=True)
                    if r2.status_code == 200 and len(r2.content) > 3000:
                        with open(fpath2, 'wb') as f3:
                            f3.write(r2.content)
                        product['images'].append(f'/assets/images/products/{fname2}')
                
                assigned += 1
                print(f"  [{sku}] {pname[:40]} -> {fname}")
            else:
                # Use remote
                product['images'] = [img_url]
                assigned += 1
                print(f"  [{sku}] {pname[:40]} -> remote")
        except:
            product['images'] = [img_url]
            assigned += 1
    else:
        # Fallback: assign unused Shopify image by category
        cat_matches = []
        for item in all_items:
            if item['images'][0] in used_images:
                continue
            cat_kws = CAT_KEYWORDS.get(cat, [])
            if any(kw in item['name'].lower() or kw in item['type'].lower() for kw in cat_kws):
                cat_matches.append(item)
        
        if not cat_matches:
            cat_matches = [i for i in all_items if i['images'][0] not in used_images]
        
        if cat_matches:
            item = cat_matches[0]
            used_images.add(item['images'][0])
            img_url = item['images'][0]
            ext = '.png' if '.png' in img_url.lower() else '.jpg'
            fname = f"{sku}{ext}"
            fpath = os.path.join(IMG_DIR, fname)
            try:
                r = requests.get(img_url, headers=HEADERS, timeout=8, stream=True)
                if r.status_code == 200 and len(r.content) > 3000:
                    with open(fpath, 'wb') as f2:
                        f2.write(r.content)
                    product['images'] = [f'/assets/images/products/{fname}']
                    assigned += 1
                    print(f"  [{sku}] {pname[:40]} -> {fname} (fallback)")
                else:
                    product['images'] = [img_url]
                    assigned += 1
            except:
                product['images'] = [img_url]
                assigned += 1

# Save
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

local = sum(1 for p in products if any(i.startswith('/assets/') for i in p.get('images',[])))
remote = sum(1 for p in products if any(i.startswith('http') for i in p.get('images',[])))
print(f"\n=== FINAL ===")
print(f"Local: {local}, Remote: {remote}, Total: {len(products)}")
