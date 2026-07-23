# WildHaven Payment Methods Unification

## Goal

Replace the inconsistent, incomplete payment drawings with a single trustworthy payment-mark system across WildHaven. The implementation must present the eight methods already named in site policy:

1. Visa
2. Mastercard
3. American Express
4. Discover
5. PayPal
6. Apple Pay
7. Google Pay
8. Shop Pay

The result should look deliberate within WildHaven's cream, forest-green, and copper design system, remain readable on mobile, and expose usable payment controls to keyboard and screen-reader users.

## Scope

The change covers every existing payment touchpoint:

- The homepage newsletter trust strip.
- The footer on every page that has a `.footer-bottom` container.
- The checkout payment-method selector.
- The checkout secure-payment reassurance line.

Login and registration pages do not have full footers and will not receive a new payment strip.

This work changes presentation and selection behavior only. It does not connect a payment processor or claim that a real transaction has been authorized.

## Asset Source

All eight marks will be downloaded as full-color SVG files from the Shopify-extracted [ActiveMerchant Payment Icons](https://github.com/activemerchant/payment_icons) library and stored locally in:

`assets/images/payments/`

The source files are:

- `visa.svg`
- `master.svg`
- `american_express.svg`
- `discover.svg`
- `paypal.svg`
- `apple_pay.svg`
- `google_pay.svg`
- `shopify_pay.svg`

The repository's MIT license and the exact source URLs will be recorded in `assets/images/payments/SOURCES.md`. The application will reference these files with `<img>` elements. No payment mark will be redrawn, approximated, converted to text, or embedded as handcrafted inline SVG.

## Rendering Architecture

A focused `PaymentMarks` object will be added to `assets/js/app.js`, which is already loaded by every HTML page. It will own:

- The ordered list of eight accepted methods.
- Local asset paths and accessible names.
- Rendering the eight-mark trust strip.
- Creating or replacing footer payment strips.
- Synchronizing the selected checkout radio button, visual active state, and card-field visibility.

Existing hardcoded payment SVG markup will be removed from the homepage, seven current payment-enabled footers, and checkout. The checkout will retain semantic radio and label markup, with local `<img>` assets replacing the inline drawings. Pages with a `.footer-bottom` but no payment container will receive one at runtime so all full footers are consistent.

The checkout will expose five selectable payment routes:

- Credit or debit card, representing Visa, Mastercard, American Express, and Discover.
- PayPal.
- Apple Pay.
- Google Pay.
- Shop Pay.

The selected route remains available to the existing checkout code through the `payment` radio group. No backend request shape will be changed.

## Visual Design

### Trust Strips

The homepage and footers will show all eight full-color marks in policy order. Each mark sits inside the artwork's native card frame without an additional decorative badge.

- Homepage height: 28–30 px.
- Footer height: 22–24 px.
- Desktop layout: one centered row where space allows.
- Mobile layout: centered wrapping with consistent 8 px gaps and no clipped marks.
- The homepage reassurance copy stays below the marks.
- Footer copyright and payment marks remain balanced; narrow screens stack them vertically.

### Checkout Selector

The selector becomes a stable grid instead of content-width pills:

- Desktop: five equal-height columns when space permits.
- Tablet: three columns, then two.
- Mobile: two columns; the card option spans both columns and the four wallets form a balanced 2 × 2 grid.
- Minimum control height: 52 px.
- Default border: WildHaven linen/gray.
- Selected border: forest green with a subtle green-tinted background.
- Keyboard focus: visible two-pixel copper outline with offset.

The card option shows the four card-network marks as a compact group alongside the text “Credit or debit card.” Wallet options show one full-color mark and their method name.

The current lock emoji will be replaced by a local Lucide lock asset so the reassurance line reads “Secure checkout · Payment details are encrypted” without relying on emoji rendering.

## Accessibility

- The trust-strip containers use `role="list"` and an accessible label describing accepted payment methods.
- Each trust-strip item has its payment name exposed to assistive technology.
- Checkout logos beside visible method names use empty `alt` text to prevent duplicated announcements.
- Checkout radio inputs remain in the accessibility tree through a visually-hidden utility class; `display: none` is prohibited.
- Arrow-key and Tab behavior remain native to the radio group.
- Selected, hover, and focus states do not rely on color alone.
- Touch targets remain at least 44 px high.
- Image dimensions are declared to prevent layout shift.

## Failure Handling

Because assets are local, normal operation does not depend on a third-party CDN. If one icon fails to load, its accessible payment name remains available and the surrounding layout stays intact.

If JavaScript does not run, checkout will retain semantic radio controls and visible method names. The payment strips are progressive trust enhancements and may be absent, but no incorrect fallback logos will be shown.

## Verification

Implementation is complete only when all checks pass:

- Source scan finds no old handcrafted payment SVGs or `display:none` payment radios.
- All eight local SVG files load with HTTP 200.
- All 19 pages with `.footer-bottom` show the same eight methods in the same order.
- Homepage trust strip shows eight methods and wraps without overflow at 390 px.
- Checkout shows five selectable routes; card fields appear only for the card route.
- Checkout radios can be reached and changed with the keyboard.
- Desktop verification uses a 1440 × 900 viewport.
- Mobile verification uses a 390 × 844 viewport.
- Browser console contains no payment-related errors.
- Before-and-after screenshots are visually compared for homepage, footer, and checkout.

## Non-Goals

- Adding or configuring a real payment gateway.
- Changing prices, tax, shipping, cart, or order calculations.
- Redesigning unrelated checkout fields or navigation.
- Adding payment claims beyond the eight methods already listed in WildHaven policy.
