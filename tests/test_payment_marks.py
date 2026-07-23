import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAYMENT_ASSETS = {
    "visa": "visa.svg",
    "mastercard": "master.svg",
    "american-express": "american_express.svg",
    "discover": "discover.svg",
    "paypal": "paypal.svg",
    "apple-pay": "apple_pay.svg",
    "google-pay": "google_pay.svg",
    "shop-pay": "shopify_pay.svg",
}


def site_html_files():
    return sorted(ROOT.glob("*.html")) + sorted((ROOT / "policies").glob("*.html"))


class PaymentMarksTests(unittest.TestCase):
    def test_local_payment_assets_are_valid_svg_files(self):
        payment_dir = ROOT / "assets" / "images" / "payments"
        for name, filename in PAYMENT_ASSETS.items():
            path = payment_dir / filename
            self.assertTrue(path.is_file(), f"missing {name}: {path}")
            source = path.read_text(encoding="utf-8")
            self.assertIn("<svg", source, f"{name} is not an SVG")

    def test_lock_asset_is_local_and_valid(self):
        path = ROOT / "assets" / "icons" / "lock.svg"
        self.assertTrue(path.is_file())
        self.assertIn("<svg", path.read_text(encoding="utf-8"))

    def test_every_page_uses_the_shared_app_script(self):
        pages = site_html_files()
        self.assertEqual(21, len(pages))
        for page in pages:
            source = page.read_text(encoding="utf-8")
            self.assertIn("/assets/js/app.js", source, str(page))

    def test_legacy_payment_drawings_are_removed(self):
        for page in site_html_files():
            source = page.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(
                    r'class="(?:footer-bottom-payment|payment-icons)"[^>]*>\s*<svg',
                    source,
                ),
                str(page),
            )

    def test_checkout_exposes_five_semantic_routes(self):
        source = (ROOT / "checkout.html").read_text(encoding="utf-8")
        values = re.findall(r'name="payment"\s+value="([^"]+)"', source)
        self.assertEqual(
            ["card", "paypal", "apple-pay", "google-pay", "shop-pay"],
            values,
        )
        self.assertNotRegex(
            source,
            r'name="payment"[^>]*style="[^"]*display\s*:\s*none',
        )
        self.assertNotIn("🔒", source)

    def test_shared_payment_configuration_lists_all_methods_in_order(self):
        source = (ROOT / "assets" / "js" / "app.js").read_text(encoding="utf-8")
        positions = []
        for method_id in PAYMENT_ASSETS:
            token = f"id: '{method_id}'"
            self.assertIn(token, source)
            positions.append(source.index(token))
        self.assertEqual(sorted(positions), positions)


if __name__ == "__main__":
    unittest.main()
