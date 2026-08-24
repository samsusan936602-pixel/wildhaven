# Catalog Image Integrity — Replacement Plan

**Goal:** Preserve the catalog while replacing every audited mismatched primary image with a real, traceable product image.

**Completed approach:**

1. Recorded 46 curated image replacements in `data/product-image-sources.json`, including source product pages and image URLs.
2. Applied those mappings to `data/products.json` and both source regeneration scripts.
3. Updated labels where the former generic product name would no longer describe the verified image.
4. Added a regression test that requires every audited product to keep its curated image mapping.
5. Re-fetched all 101 primary images and visually reviewed the regenerated contact sheets.
6. Publish only after the test suite and public production data both verify.

**Guardrails:** Images are HTTPS, sources are traceable by product page, and any future product-source regeneration must preserve the curated mappings.
