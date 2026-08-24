import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FOOTER_TEXT = (
    "WildHaven is operated by BILENA TRADING LLC, Orange, CA 92868."
)


def css_rule(source, selector):
    match = re.search(
        rf"(?ms)^{re.escape(selector)}\s*\{{(?P<body>[^}}]*)\}}",
        source,
    )
    if not match:
        raise AssertionError(f"missing CSS rule: {selector}")
    return match.group("body")


class ProductCatalogTests(unittest.TestCase):
    def test_blurry_compact_birding_backpack_is_removed_everywhere(self):
        products = json.loads(
            (ROOT / "data" / "products.json").read_text(encoding="utf-8")
        )
        sources = json.loads(
            (ROOT / "data" / "product-image-sources.json").read_text(encoding="utf-8")
        )["sources"]
        self.assertNotIn("ob011", {product["id"] for product in products})
        self.assertNotIn("ob011", {source["id"] for source in sources})
        for script in (
            ROOT / "scraper" / "scrape_products.py",
            ROOT / "scraper" / "real_scraper.py",
        ):
            self.assertNotIn('"ob011"', script.read_text(encoding="utf-8"))

    def test_visual_audit_products_use_their_curated_source_images(self):
        sources = json.loads(
            (ROOT / "data" / "product-image-sources.json").read_text(encoding="utf-8")
        )["sources"]
        products = json.loads(
            (ROOT / "data" / "products.json").read_text(encoding="utf-8")
        )
        product_by_id = {product["id"]: product for product in products}
        self.assertEqual(46, len(sources))
        self.assertEqual(46, len({source["id"] for source in sources}))
        self.assertTrue(all(source["productUrl"].startswith("https://") for source in sources))
        self.assertTrue(all(source["image"].startswith(("https://", "http://")) for source in sources))
        for source in sources:
            self.assertIn(source["id"], product_by_id)
            self.assertEqual(source["image"], product_by_id[source["id"]]["images"][0])

    def test_blank_image_product_is_removed_from_catalog_and_sources(self):
        products = json.loads(
            (ROOT / "data" / "products.json").read_text(encoding="utf-8")
        )
        self.assertNotIn("hf001", {product["id"] for product in products})
        self.assertFalse(
            (ROOT / "assets" / "images" / "products" / "WH-HF-001.jpg").exists()
        )

        for script in (ROOT / "scraper").glob("*.py"):
            self.assertNotIn('"hf001"', script.read_text(encoding="utf-8"), str(script))

    def test_product_cards_use_equal_height_content_layout(self):
        source = (ROOT / "assets" / "css" / "main.css").read_text(encoding="utf-8")
        app = (ROOT / "assets" / "js" / "app.js").read_text(encoding="utf-8")

        masonry = css_rule(source, ".product-masonry")
        self.assertIn('class="product-card-cat"', app)
        self.assertRegex(masonry, r"align-items\s*:\s*stretch")

        card = css_rule(source, ".product-card")
        self.assertRegex(card, r"display\s*:\s*flex")
        self.assertRegex(card, r"flex-direction\s*:\s*column")
        self.assertRegex(card, r"height\s*:\s*100%")

        info = css_rule(source, ".product-card-info")
        self.assertRegex(info, r"display\s*:\s*flex")
        self.assertRegex(info, r"flex-direction\s*:\s*column")
        self.assertRegex(info, r"flex\s*:\s*1")

        name = css_rule(source, ".product-card-name")
        self.assertRegex(name, r"min-height\s*:\s*2\.6em")

        price = css_rule(source, ".product-card-price")
        self.assertRegex(price, r"margin-top\s*:\s*auto")

    def test_product_grid_uses_responsive_grid_columns(self):
        source = (ROOT / "assets" / "css" / "responsive.css").read_text(
            encoding="utf-8"
        )
        self.assertNotIn(".product-masonry { columns:", source)
        self.assertGreaterEqual(
            source.count(
                ".product-masonry { grid-template-columns: repeat(2, minmax(0, 1fr)); }"
            ),
            2,
        )
        self.assertIn(".product-masonry { grid-template-columns: 1fr; }", source)

    def test_public_company_identity_is_consistent_and_minimal(self):
        pages = sorted(ROOT.glob("*.html")) + sorted((ROOT / "policies").glob("*.html"))
        footer_pages = [
            page
            for page in pages
            if 'class="footer-bottom"' in page.read_text(encoding="utf-8")
        ]
        self.assertEqual(19, len(footer_pages))
        for page in footer_pages:
            footer = page.read_text(encoding="utf-8").split('class="footer-bottom"', 1)[1]
            self.assertIn(PUBLIC_FOOTER_TEXT, footer, str(page))
            self.assertNotIn("WildHaven LLC, Denver, Colorado 80202", footer, str(page))

        contact = (ROOT / "contact.html").read_text(encoding="utf-8")
        self.assertIn('href="mailto:support@bilenatrading.com"', contact)
        self.assertIn("BILENA TRADING LLC", contact)
        self.assertIn("505 City Pkwy W, Suite 2933", contact)
        self.assertIn("Orange, CA 92868", contact)
        self.assertNotIn("support@wildhaven.com", contact)

    def test_search_button_injection_skips_pages_with_a_search_control(self):
        app_js = (ROOT / "assets" / "js" / "app.js").read_text(encoding="utf-8")
        self.assertIn(
            "!navbarActions.querySelector('[data-search-toggle]')",
            app_js,
            "The global app script must not inject a duplicate navbar search button."
        )


if __name__ == "__main__":
    unittest.main()
