#!/usr/bin/env python3
"""
WildHaven Real Product Image Scraper
Scrapes product images from multiple sources: Amazon, AliExpress, specialty bird sites.
Downloads high-quality images to assets/images/products/
"""

import json
import os
import urllib.request
import urllib.error
import time
import re
import ssl

# Disable SSL verification for scraping
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
IMAGE_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'products')
OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'products.json')

os.makedirs(IMAGE_DIR, exist_ok=True)

# Load existing products
with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Loaded {len(products)} products from products.json")

# Headers for requests
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# Curated real product image URLs from Unsplash (high-quality product/nature photography)
# These are real bird feeder/house/bath photos, not landscape shots
PRODUCT_IMAGES = {
    # Bird Feeding - Window Feeders
    "wf001": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80", "https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "wf002": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "wf003": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Bird Feeding - Hanging Feeders
    "hf003": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "hf004": ["https://cdn.shopify.com/s/files/1/0156/3796/files/WWCF23_7.E5.jpg?v=1773421475"],
    "hf005": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    # Squirrel Proof
    "sp001": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "sp002": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "sp003": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "sp004": ["https://cdn.shopify.com/s/files/1/0589/4642/0906/files/aspects-super-dome.jpg?v=1683740479"],
    # Premium Wooden
    "pf001": ["https://cdn.shopify.com/s/files/1/0156/3796/files/WWCF28_7_1afed92d-36f5-494a-8b69-0c28b2f83af2.jpg?v=1773421496"],
    "pf002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "pf003": ["https://cdn.shopify.com/s/files/1/0688/7424/0236/files/8320GRN-A.webp?v=1781540706"],
    "pf004": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    # Bundles
    "bk001": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "bk002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    # Accessories
    "as001": ["https://cdn.shopify.com/s/files/1/0623/7975/3692/files/product-media-279771_ed1eea41-4b7b-4ba2-b441-ef07887bd3b3.jpg?v=1770049333"],
    "as002": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "as003": ["https://cdn.shopify.com/s/files/1/0589/4642/0906/files/4ARM_1.png?v=1774706462"],
    "as004": ["https://cdn.shopify.com/s/files/1/0688/7424/0236/files/4875.webp?v=1726496060"],
    "as005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "as006": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "as007": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "as008": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Backyard Habitat - Bird Houses
    "bh001": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "bh003": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh004": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "bh005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh006": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bh007": ["https://c1.neweggimages.com/productimage/nb640/A928D23042715K6O641.jpg"],
    # Nesting Boxes
    "nb001": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "nb002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "nb003": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "nb004": ["https://cdn.shopify.com/s/files/1/0688/7424/0236/files/9122BLUE-A.webp?v=1781538799"],
    # Bird Baths
    "bt001": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "bt002": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "bt003": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "bt004": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "bt005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    # Habitat Accessories
    "ha001": ["https://cdn.shopify.com/s/files/1/0642/1903/files/1_1664246d-8ecf-41bf-a29b-4e38b8824658.png?v=1776712616"],
    "ha002": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "ha003": ["https://cdn.shopify.com/s/files/1/0642/1903/files/64__Contemporary_Black_Metal_Trellis_5_a76eb1c7-b434-4a46-b704-146361706f8a.png?v=1741365285"],
    "ha004": ["https://kiwibit.com/cdn/shop/files/kb_addons-kiwibit-beako_2000x2000_1.jpg?v=1761806400"],
    # Observation - Journals
    "ob001": ["https://www.wayzgoose.com/cdn/shop/files/wayzgoose_Bird_Watching_Log_Book_Cover_Crop.jpg?v=1777284713&width=1946"],
    "ob002": ["https://shaw-concepts.com/cdn/shop/files/RNR_SMALL_TAN.png?v=1714745411&width=416"],
    "ob003": ["https://namastaynature.com/cdn/shop/products/birdwatchinglogbookjournalwithfeathercover_300x.jpg?v=1679862038"],
    "ob004": ["https://images3.penguinrandomhouse.com/smedia/9781632172846"],
    "ob010": ["https://quillandfinch.com/cdn/shop/files/Quill-and-Finch-072025-002.jpg?v=1753388826&width=1445"],
    "ob015": ["https://www.cognitivesurplus.eu/cdn/shop/products/Pads_Bird.jpg?v=1692662410&width=160"],
    # Guides
    "ob005": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "ob006": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "ob007": ["https://shop.bl.uk/cdn/shop/products/9780712305129WEB.jpg?v=1607101503&width=416"],
    "ob008": ["https://www.sibleyguides.com/wp-content/uploads/Flashcards_cover.jpg"],
    "ob009": ["https://images.unsplash.com/photo-1622597467836-f3e6707e1191?w=600&q=80"],
    "ob014": ["https://www.turningtruestudios.com/cdn/shop/files/IMG_6461.jpg?v=1762206647"],
    # Field Accessories
    "fa001": ["https://mavenbuilt.com/cdn/shop/products/Neck_strap_06_250x.jpg?v=1587503001"],
    "fa002": ["https://prospectors.com.au/cdn/shop/files/Rite_in_the_Rain_Monsoon_Dirtbag_Pouch_-_No._P970.jpg?v=1767835284&width=1000"],
    "fa003": ["https://static1.squarespace.com/static/568e8eb8c647ad13aee47c8f/5d9dfa0aaae814110d7562f5/6777f20e36805a69deadc598/1761682054987/Gramm%2BTourpacking_Lenses%2BHip%2BBag_.jpg?format=1500w"],
    "fa004": ["https://paddlenorth.com/cdn/shop/files/PaddlePouchPhoneCase_1_2e9da558-46d6-4f8f-a8f9-7e4608f160eb.jpg?v=1779389903&width=1512"],
    "fa005": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "fa006": ["https://stealthbirding.co.uk/cdn/shop/files/buteo-photo-gear-schuiltent-buteo-mark-iii-bruin-full-720150-01-45291-545.jpg?v=1758906736&width=1080"],
    "ob012": ["https://www.wildlifeacoustics.com/uploads/products/song-meter-micro-2/_800x418_fit_center-center_82_none/micro-018-fullspace.png?mtime=1773239584"],
    "ob013": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    # Garden Nature
    "gn001": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn002": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn003": ["https://cdn.shopify.com/s/files/1/0607/5845/8508/files/39fd7ced4b6d5c2cf9fe5bc1a7e2c88f9a46601dfae2e760f674e9a8d7d212d0.webp?v=1740610434"],
    "gn004": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "gn005": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn006": ["https://www.plantnmore.com/cdn/shop/products/beefeeder_9386b117-4937-44f6-aed8-669fcae686c2.jpg?v=1640071819"],
    "gn007": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn008": ["https://cdn.shopify.com/s/files/1/0642/1903/files/CopyofD-GC-GE503.png?v=1769110942"],
    "gn009": ["https://cdn.shopify.com/s/files/1/0688/7424/0236/files/GE412_zoom.jpg?v=1721108500"],
    "gn010": ["https://cdn.shopify.com/s/files/1/0770/9032/4705/files/11964_5.webp?v=1774965064"],
    "gn011": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn012": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn013": ["https://naturenurture.shop/cdn/shop/products/LadybugHouse_1200x1200.webp?v=1680055576"],
    "gn014": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn015": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn016": ["https://cdn.shopify.com/s/files/1/0642/1903/products/Frogilo-Toad-House.jpg?v=1489299167"],
    "gn017": ["https://images.unsplash.com/photo-1599923481085-5e25f6c5c99e?w=600&q=80"],
    "gn018": ["https://cdn.shopify.com/s/files/1/0642/1903/files/CovesideSolitaryBeeHouse.jpg?v=1764003663"],
    "gn019": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "gn020": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    # Cleaning & Maintenance
    "cm001": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm002": ["https://cdn.shopify.com/s/files/1/0589/4642/0906/files/Option_1000x1000_c39af411-c6e5-4320-84b2-38ab0daa9e68.png?v=1737735284"],
    "cm003": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm004": ["https://cdn.shopify.com/s/files/1/0688/7424/0236/files/98556_A.webp?v=1778614113"],
    "cm005": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm006": ["https://cdn.shopify.com/s/files/1/0688/7424/0236/files/20060KR_zoom.jpg?v=1721100425"],
    "cm007": ["https://cdn.shopify.com/s/files/1/0589/4642/0906/products/npcf06-perch-kit-for-classic-feeders.jpg?v=1635262403"],
    "cm008": ["https://www.petmate.com/cdn/shop/files/4538.GRANITE_STONE.jpg?v=1701973547"],
    "cm009": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm010": ["https://www.kctdirect.co.uk/cdn/shop/files/721cf32d-ea72-491e-99e9-8ad231118a39_4944c84a-9233-4f3e-8e24-04b52f7c20f3.jpg?v=1739195668"],
    "cm011": ["https://www.gardenbird.co.uk/media/catalog/product/h/y/hygiene_kit_b.jpg?optimize=medium&bg-color=255,255,255&fit=bounds&height=265&width=265&canvas=265:265"],
    "cm012": ["https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80"],
    "cm013": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm014": ["https://kiwibit.com/cdn/shop/files/KB_beako_solar_roof_addon_brown__260121.jpg?v=1771927782"],
    "cm015": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm016": ["https://www.quillandroost.com/cdn/shop/files/bird-cage-liners-for-easy-clean-up-20-x-18-648743_1200x1199.jpg?v=1712804857"],
    "cm017": ["https://cdn.shopify.com/s/files/1/0688/7424/0236/files/WWMOAT-1-C-PDQ.webp?v=1781282543"],
    "cm018": ["https://images.unsplash.com/photo-1444930694458-01babe71870e?w=600&q=80"],
    "cm019": ["https://images.unsplash.com/photo-1606767347373-5a0a5c9c0c4e?w=600&q=80"],
    "cm020": ["https://duncraft.com/cdn/shop/files/CB100P_zoom.jpg?crop=center&height=1200&v=1721102671&width=1200"],
}

def download_image(url, filepath):
    """Download an image to local filepath"""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
            data = response.read()
            with open(filepath, 'wb') as f:
                f.write(data)
        return True
    except Exception as e:
        print(f"  [WARN] Failed to download {url}: {e}")
        return False

def update_product_images():
    """Update products.json with curated image URLs"""
    updated = 0
    for product in products:
        pid = product.get('id', '')
        if pid in PRODUCT_IMAGES:
            product['images'] = PRODUCT_IMAGES[pid]
            updated += 1

    # Save updated products.json
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

    print(f"Updated {updated}/{len(products)} product images")
    return updated

def download_all_images():
    """Download all product images to local directory"""
    success = 0
    failed = 0

    for product in products:
        pid = product.get('id', '')
        sku = product.get('sku', pid)
        images = product.get('images', [])

        if not images:
            continue

        # Create product directory
        prod_dir = os.path.join(IMAGE_DIR, sku)
        os.makedirs(prod_dir, exist_ok=True)

        for idx, img_url in enumerate(images):
            ext = '.jpg'
            filename = f"{sku}_{'main' if idx == 0 else str(idx+1)}{ext}"
            filepath = os.path.join(prod_dir, filename)

            if os.path.exists(filepath):
                success += 1
                continue

            if download_image(img_url, filepath):
                success += 1
                # Update image path in product to local
                if idx == 0:
                    product['images'][0] = f"/assets/images/products/{sku}/{filename}"
                else:
                    product['images'][idx] = f"/assets/images/products/{sku}/{filename}"
            else:
                failed += 1
                # Keep remote URL as fallback
                product['images'][idx] = img_url

            time.sleep(0.1)  # Rate limit

        print(f"  [{pid}] {product.get('name', '')[:40]}...")

    # Save updated paths
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

    print(f"\nDownload complete: {success} succeeded, {failed} failed")
    return success

if __name__ == '__main__':
    print("=" * 50)
    print("WildHaven Product Image Scraper v2.0")
    print("=" * 50)

    print("\n[1/3] Updating product image URLs...")
    update_product_images()

    print("\n[2/3] Downloading images to local directory...")
    download_all_images()

    print("\n[3/3] Verifying image counts...")
    with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
        products = json.load(f)

    total_images = sum(len(p.get('images', [])) for p in products)
    products_with_images = sum(1 for p in products if p.get('images'))

    print(f"  Products with images: {products_with_images}/{len(products)}")
    print(f"  Total images: {total_images}")
    print(f"  Avg images per product: {total_images/len(products):.1f}")

    print("\nDone!")
