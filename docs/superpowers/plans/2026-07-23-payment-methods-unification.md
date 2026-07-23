# Payment Methods Unification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace every incomplete inline payment drawing with eight consistent local full-color marks and an accessible, responsive checkout selector.

**Architecture:** Keep the static HTML architecture and add a focused `PaymentMarks` object to the existing globally loaded `assets/js/app.js`. Checkout retains semantic HTML radio controls, while JavaScript renders trust strips into every full footer and synchronizes checkout selection state. All third-party artwork is stored locally from pinned upstream revisions.

**Tech Stack:** Static HTML5, CSS custom properties and responsive grid, vanilla JavaScript, Python `unittest`, Playwright CLI, Shopify-extracted ActiveMerchant Payment Icons, Lucide.

---

## File Structure

- Create `assets/images/payments/*.svg`: eight full-color payment marks.
- Create `assets/images/payments/SOURCES.md`: pinned source and license record.
- Create `assets/icons/lock.svg`: real lock icon from Lucide.
- Create `tests/__init__.py`: makes the regression tests importable.
- Create `tests/test_payment_marks.py`: structural and asset regression coverage.
- Modify `assets/js/app.js`: centralized payment-mark rendering and checkout state.
- Modify `assets/css/main.css`: payment strips, checkout grid, focus states, and screen-reader utility.
- Modify `assets/css/responsive.css`: tablet and mobile payment layouts.
- Modify `index.html`: replace the homepage and footer inline marks with render targets.
- Modify `about.html`, `cart.html`, `learn.html`, `product.html`, `shop.html`: remove legacy footer drawings.
- Modify `checkout.html`: semantic five-route selector, local marks, secure line, and clean footer target.

### Task 1: Add Payment-Mark Regression Tests

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/test_payment_marks.py`

- [ ] **Step 1: Add the importable test package**

Create an empty `tests/__init__.py`.

- [ ] **Step 2: Write the failing structural and asset tests**

Create `tests/test_payment_marks.py`:

```python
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
```

- [ ] **Step 3: Run the tests and confirm the expected failure**

Run:

```powershell
python -m unittest tests.test_payment_marks -v
```

Expected: failures for the missing payment directory, missing lock asset, legacy inline SVG markup, four checkout routes, and missing shared JavaScript configuration.

- [ ] **Step 4: Commit the failing tests**

```powershell
git add -- tests/__init__.py tests/test_payment_marks.py
git commit -m "test: define unified payment mark requirements"
```

### Task 2: Add Pinned Full-Color Brand Assets

**Files:**
- Create: `assets/images/payments/visa.svg`
- Create: `assets/images/payments/master.svg`
- Create: `assets/images/payments/american_express.svg`
- Create: `assets/images/payments/discover.svg`
- Create: `assets/images/payments/paypal.svg`
- Create: `assets/images/payments/apple_pay.svg`
- Create: `assets/images/payments/google_pay.svg`
- Create: `assets/images/payments/shopify_pay.svg`
- Create: `assets/images/payments/SOURCES.md`
- Create: `assets/icons/lock.svg`

- [ ] **Step 1: Create the asset directory**

```powershell
New-Item -ItemType Directory -Force -Path assets/images/payments
```

- [ ] **Step 2: Download all eight marks from the pinned ActiveMerchant revision**

Use revision `466cecf31002f53c059587f23e569389073b6cf2`:

```powershell
$revision = '466cecf31002f53c059587f23e569389073b6cf2'
$base = "https://raw.githubusercontent.com/activemerchant/payment_icons/$revision/app/assets/images/payment_icons"
$files = @(
  'visa.svg',
  'master.svg',
  'american_express.svg',
  'discover.svg',
  'paypal.svg',
  'apple_pay.svg',
  'google_pay.svg',
  'shopify_pay.svg'
)
foreach ($file in $files) {
  Invoke-WebRequest -Uri "$base/$file" -OutFile "assets/images/payments/$file"
}
```

- [ ] **Step 3: Download the pinned Lucide lock icon**

Use revision `138ce8e748546d190432ee11fe11c417c57fd11a`:

```powershell
Invoke-WebRequest `
  -Uri 'https://raw.githubusercontent.com/lucide-icons/lucide/138ce8e748546d190432ee11fe11c417c57fd11a/icons/lock.svg' `
  -OutFile 'assets/icons/lock.svg'
```

- [ ] **Step 4: Record exact provenance**

Create `assets/images/payments/SOURCES.md`:

```markdown
# Payment Mark Sources

The payment SVGs in this directory come from
[ActiveMerchant Payment Icons](https://github.com/activemerchant/payment_icons),
an MIT-licensed payment icon library extracted from Shopify.

- Revision: `466cecf31002f53c059587f23e569389073b6cf2`
- Source directory:
  `app/assets/images/payment_icons/`
- Retrieved: 2026-07-23

Files:

- `visa.svg`
- `master.svg`
- `american_express.svg`
- `discover.svg`
- `paypal.svg`
- `apple_pay.svg`
- `google_pay.svg`
- `shopify_pay.svg`

The lock icon at `assets/icons/lock.svg` comes from
[Lucide](https://github.com/lucide-icons/lucide) at revision
`138ce8e748546d190432ee11fe11c417c57fd11a` under the ISC license.
```

- [ ] **Step 5: Run the asset tests**

Run:

```powershell
python -m unittest `
  tests.test_payment_marks.PaymentMarksTests.test_local_payment_assets_are_valid_svg_files `
  tests.test_payment_marks.PaymentMarksTests.test_lock_asset_is_local_and_valid -v
```

Expected: two tests pass.

- [ ] **Step 6: Commit the sourced assets**

```powershell
git add -- assets/images/payments assets/icons/lock.svg
git commit -m "assets: add sourced payment marks"
```

### Task 3: Centralize Trust Strips and Checkout State

**Files:**
- Modify: `assets/js/app.js`
- Modify: `index.html`
- Modify: `about.html`
- Modify: `cart.html`
- Modify: `checkout.html`
- Modify: `learn.html`
- Modify: `product.html`
- Modify: `shop.html`

- [ ] **Step 1: Initialize the payment system from the existing DOM-ready entry point**

Add `initPaymentMarks();` to the existing `DOMContentLoaded` callback before page-specific product rendering.

- [ ] **Step 2: Add the focused `PaymentMarks` implementation**

Add this unit near the top of `assets/js/app.js`, after the DOM-ready callback:

```javascript
const PaymentMarks = {
  methods: [
    { id: 'visa', name: 'Visa', file: 'visa.svg' },
    { id: 'mastercard', name: 'Mastercard', file: 'master.svg' },
    { id: 'american-express', name: 'American Express', file: 'american_express.svg' },
    { id: 'discover', name: 'Discover', file: 'discover.svg' },
    { id: 'paypal', name: 'PayPal', file: 'paypal.svg' },
    { id: 'apple-pay', name: 'Apple Pay', file: 'apple_pay.svg' },
    { id: 'google-pay', name: 'Google Pay', file: 'google_pay.svg' },
    { id: 'shop-pay', name: 'Shop Pay', file: 'shopify_pay.svg' }
  ],

  assetPath(file) {
    return `/assets/images/payments/${file}`;
  },

  renderStrip(container) {
    container.classList.add('payment-mark-list');
    container.setAttribute('role', 'list');
    container.setAttribute('aria-label', 'Accepted payment methods');
    container.innerHTML = this.methods.map(method => `
      <span class="payment-mark" role="listitem">
        <img
          src="${this.assetPath(method.file)}"
          alt="${method.name}"
          width="48"
          height="32"
          loading="lazy"
        >
      </span>
    `).join('');
  },

  initTrustStrips() {
    document.querySelectorAll('[data-payment-strip]').forEach(container => {
      this.renderStrip(container);
    });

    document.querySelectorAll('.footer-bottom').forEach(footerBottom => {
      let container = footerBottom.querySelector('.footer-bottom-payment');
      if (!container) {
        container = document.createElement('div');
        container.className = 'footer-bottom-payment';
        footerBottom.appendChild(container);
      }
      this.renderStrip(container);
    });
  },

  initCheckout() {
    const methods = document.querySelectorAll('.payment-method input[name="payment"]');
    const cardFields = document.getElementById('card-fields');
    if (!methods.length || !cardFields) return;

    const sync = () => {
      methods.forEach(input => {
        input.closest('.payment-method')?.classList.toggle('active', input.checked);
      });
      const selected = document.querySelector('.payment-method input[name="payment"]:checked');
      cardFields.hidden = selected?.value !== 'card';
    };

    methods.forEach(input => input.addEventListener('change', sync));
    sync();
  },

  init() {
    this.initTrustStrips();
    this.initCheckout();
  }
};

function initPaymentMarks() {
  PaymentMarks.init();
}
```

- [ ] **Step 3: Replace homepage payment drawings with a progressive render target**

In `index.html`, replace the contents of `.newsletter-trust .payment-icons` with:

```html
<div class="payment-icons" data-payment-strip></div>
```

Replace the contents of the homepage `.footer-bottom-payment` with:

```html
<div class="footer-bottom-payment" data-payment-strip></div>
```

- [ ] **Step 4: Remove legacy footer drawings from the other six pages**

In `about.html`, `cart.html`, `checkout.html`, `learn.html`, `product.html`, and `shop.html`, replace each existing footer payment block with:

```html
<div class="footer-bottom-payment" data-payment-strip></div>
```

- [ ] **Step 5: Replace the checkout selector with semantic five-route markup**

Replace the current checkout payment heading and `.payment-methods` block with:

```html
<h3 id="payment-method-heading" style="margin-top:32px;">Payment Method</h3>
<fieldset class="payment-methods" aria-labelledby="payment-method-heading">
  <legend class="visually-hidden">Choose a payment method</legend>

  <label class="payment-method payment-method-card active">
    <input class="visually-hidden" type="radio" name="payment" value="card" checked>
    <span class="payment-method-logos" aria-hidden="true">
      <img src="/assets/images/payments/visa.svg" alt="" width="32" height="21">
      <img src="/assets/images/payments/master.svg" alt="" width="32" height="21">
      <img src="/assets/images/payments/american_express.svg" alt="" width="32" height="21">
      <img src="/assets/images/payments/discover.svg" alt="" width="32" height="21">
    </span>
    <span>Credit or debit card</span>
  </label>

  <label class="payment-method">
    <input class="visually-hidden" type="radio" name="payment" value="paypal">
    <img class="payment-method-logo" src="/assets/images/payments/paypal.svg" alt="" width="48" height="32">
    <span>PayPal</span>
  </label>

  <label class="payment-method">
    <input class="visually-hidden" type="radio" name="payment" value="apple-pay">
    <img class="payment-method-logo" src="/assets/images/payments/apple_pay.svg" alt="" width="48" height="32">
    <span>Apple Pay</span>
  </label>

  <label class="payment-method">
    <input class="visually-hidden" type="radio" name="payment" value="google-pay">
    <img class="payment-method-logo" src="/assets/images/payments/google_pay.svg" alt="" width="48" height="32">
    <span>Google Pay</span>
  </label>

  <label class="payment-method">
    <input class="visually-hidden" type="radio" name="payment" value="shop-pay">
    <img class="payment-method-logo" src="/assets/images/payments/shopify_pay.svg" alt="" width="48" height="32">
    <span>Shop Pay</span>
  </label>
</fieldset>
```

- [ ] **Step 6: Replace the checkout emoji reassurance**

Replace the current inline-styled reassurance paragraph with:

```html
<p class="checkout-security">
  <img src="/assets/icons/lock.svg" alt="" width="16" height="16">
  <span>Secure checkout · Payment details are encrypted</span>
</p>
```

- [ ] **Step 7: Remove the old checkout click handler**

Delete the `// Payment method toggle` block from checkout's inline `DOMContentLoaded` handler. `PaymentMarks.initCheckout()` now owns state synchronization.

- [ ] **Step 8: Run the structural tests**

Run:

```powershell
python -m unittest tests.test_payment_marks -v
```

Expected: all tests pass except any CSS/browser checks that have not yet been performed.

- [ ] **Step 9: Commit the rendering and semantic markup**

```powershell
git add -- assets/js/app.js index.html about.html cart.html checkout.html learn.html product.html shop.html
git commit -m "feat: unify payment marks across storefront"
```

### Task 4: Add Responsive and Accessible Styling

**Files:**
- Modify: `assets/css/main.css`
- Modify: `assets/css/responsive.css`

- [ ] **Step 1: Replace the old payment icon styles**

In `assets/css/main.css`, replace the existing `.payment-icons`, `.payment-icon`, and footer payment rules with:

```css
/* ===== Payment Marks ===== */
.payment-icons,
.payment-mark-list,
.footer-bottom-payment {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 8px;
}

.payment-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  line-height: 0;
}

.payment-mark img {
  display: block;
  width: auto;
  height: 30px;
}

.footer-bottom-payment {
  justify-content: flex-end;
  max-width: 480px;
}

.footer-bottom-payment .payment-mark img {
  height: 24px;
}
```

- [ ] **Step 2: Replace the checkout payment-method styles**

Replace the current `.payment-methods` and `.payment-method` rules with:

```css
.visually-hidden {
  position: absolute !important;
  width: 1px !important;
  height: 1px !important;
  padding: 0 !important;
  margin: -1px !important;
  overflow: hidden !important;
  clip: rect(0, 0, 0, 0) !important;
  white-space: nowrap !important;
  border: 0 !important;
}

.payment-methods {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 10px;
}

.payment-method {
  min-width: 0;
  min-height: 56px;
  padding: 10px 12px;
  border: 1px solid var(--gray-1);
  border-radius: var(--r-sm);
  background: var(--white);
  color: var(--ink);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  text-align: center;
  font-size: 0.82rem;
  line-height: 1.25;
  transition: border-color var(--t-fast), background var(--t-fast), box-shadow var(--t-fast);
}

.payment-method:hover {
  border-color: var(--sage);
}

.payment-method.active,
.payment-method:has(input:checked) {
  border-color: var(--forest);
  background: rgba(26, 58, 46, 0.05);
  box-shadow: inset 0 0 0 1px var(--forest);
}

.payment-method:focus-within {
  outline: 2px solid var(--copper);
  outline-offset: 2px;
}

.payment-method-logo {
  display: block;
  width: auto;
  height: 24px;
  flex: 0 0 auto;
}

.payment-method-card {
  flex-direction: column;
}

.payment-method-logos {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 3px;
}

.payment-method-logos img {
  display: block;
  width: auto;
  height: 18px;
}

#card-fields[hidden] {
  display: none !important;
}

.checkout-security {
  margin-top: 14px;
  color: var(--gray-3);
  font-size: 0.8rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  text-align: center;
}

.checkout-security img {
  width: 16px;
  height: 16px;
  flex: 0 0 auto;
}
```

- [ ] **Step 3: Add tablet and mobile layouts**

In the `max-width: 1200px` block of `assets/css/responsive.css`, add:

```css
.payment-methods { grid-template-columns: repeat(3, minmax(0, 1fr)); }
```

In the `max-width: 768px` block, replace the legacy payment sizing rules with:

```css
.payment-icons,
.footer-bottom-payment { gap: 7px; }
.payment-mark img { height: 25px; }
.footer-bottom-payment {
  justify-content: center;
  max-width: 100%;
}
.footer-bottom-payment .payment-mark img { height: 22px; }
.payment-methods { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.payment-method-card { grid-column: 1 / -1; }
```

- [ ] **Step 4: Run tests and CSS source checks**

Run:

```powershell
python -m unittest tests.test_payment_marks -v
rg -n "payment-method svg|footer-bottom-payment svg|display:none.*name=.payment" assets/css checkout.html
```

Expected: all unit tests pass and `rg` returns no legacy payment-specific matches.

- [ ] **Step 5: Commit the visual system**

```powershell
git add -- assets/css/main.css assets/css/responsive.css
git commit -m "style: polish responsive payment controls"
```

### Task 5: Verify All Pages and Checkout Interactions

**Files:**
- Create: `output/playwright/payment-unified/home-desktop.png`
- Create: `output/playwright/payment-unified/footer-desktop.png`
- Create: `output/playwright/payment-unified/checkout-desktop.png`
- Create: `output/playwright/payment-unified/home-mobile.png`
- Create: `output/playwright/payment-unified/footer-mobile.png`
- Create: `output/playwright/payment-unified/checkout-mobile.png`

- [ ] **Step 1: Run the complete regression suite**

```powershell
python -m unittest tests.test_payment_marks -v
```

Expected: six tests pass.

- [ ] **Step 2: Confirm every local SVG returns HTTP 200**

With `python -m http.server 3000 --bind 127.0.0.1` running, request:

```powershell
$files = @(
  'visa.svg',
  'master.svg',
  'american_express.svg',
  'discover.svg',
  'paypal.svg',
  'apple_pay.svg',
  'google_pay.svg',
  'shopify_pay.svg'
)
foreach ($file in $files) {
  $status = curl.exe --noproxy '*' -s -o NUL -w '%{http_code}' "http://127.0.0.1:3000/assets/images/payments/$file"
  Write-Output "$file $status"
}
```

Expected: eight `200` responses.

- [ ] **Step 3: Verify all 19 full footers in Playwright**

Open each page with a `.footer-bottom`, then evaluate:

```javascript
({
  marks: document.querySelectorAll('.footer-bottom-payment .payment-mark').length,
  names: [...document.querySelectorAll('.footer-bottom-payment img')].map(img => img.alt)
})
```

Expected on every page:

```json
{
  "marks": 8,
  "names": [
    "Visa",
    "Mastercard",
    "American Express",
    "Discover",
    "PayPal",
    "Apple Pay",
    "Google Pay",
    "Shop Pay"
  ]
}
```

- [ ] **Step 4: Verify checkout behavior with a cart item**

Set `wildhaven_cart` to one valid item, open `/checkout.html`, and verify:

- Five payment radios exist.
- Selecting PayPal hides `#card-fields`.
- Selecting card reveals `#card-fields`.
- Tab reaches the radio group and the focused label has a visible outline.
- Arrow keys change the checked radio.
- No payment-related console errors appear.

- [ ] **Step 5: Capture desktop evidence**

At `1440 × 900`, capture the homepage trust strip, a full footer, and the checkout payment area into `output/playwright/payment-unified/`.

Expected: eight complete marks in trust locations and five even checkout routes without clipping.

- [ ] **Step 6: Capture mobile evidence**

At `390 × 844`, capture the same three locations.

Expected: trust strips wrap centrally; the checkout card route spans both columns; wallet routes form a balanced 2 × 2 grid.

- [ ] **Step 7: Compare before and after**

Inspect each new screenshot beside:

- `output/playwright/payment-audit/home-newsletter-desktop.png`
- `output/playwright/payment-audit/footer-desktop.png`
- `output/playwright/payment-audit/checkout-payment-desktop.png`
- `output/playwright/payment-audit/home-newsletter-mobile.png`
- `output/playwright/payment-audit/footer-mobile.png`
- `output/playwright/payment-audit/checkout-payment-mobile.png`

Confirm complete brand marks, consistent density, readable spacing, and no mobile overflow.

- [ ] **Step 8: Final repository checks**

```powershell
git diff --check
git status --short
```

Expected: no whitespace errors. Only intentional source changes and Playwright artifacts remain.

- [ ] **Step 9: Commit verification-support changes if any**

If verification required a source correction, stage only the corrected source and test files:

```powershell
git add -- tests assets/js/app.js assets/css/main.css assets/css/responsive.css index.html about.html cart.html checkout.html learn.html product.html shop.html
git commit -m "fix: finalize payment mark verification"
```
