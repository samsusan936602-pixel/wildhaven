#!/usr/bin/env python3
"""Check variants and add review section to product detail page."""
import json

with open('data/products.json', 'r', encoding='utf-8') as f:
    products = json.load(f)

variants = [p for p in products if p.get('variants')]
print(f'Products with variants: {len(variants)}')
for p in variants[:5]:
    v = p['variants']
    print(f"  {p['id']}: {p['name'][:35]} | label={v.get('label','?')} options={v.get('options',[])}")

no_desc = sum(1 for p in products if not p.get('description'))
no_specs = sum(1 for p in products if not p.get('specs'))
print(f'Missing description: {no_desc}')
print(f'Missing specs: {no_specs}')
print(f'Total products: {len(products)}')
