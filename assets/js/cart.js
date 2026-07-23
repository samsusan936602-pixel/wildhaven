/**
 * WildHaven - Shopping Cart Logic
 * Uses localStorage. Backend-ready via WildHavenAPI.
 */

const Cart = {
  key: 'wildhaven_cart',

  get() {
    try {
      return JSON.parse(localStorage.getItem(this.key)) || [];
    } catch {
      return [];
    }
  },

  save(items) {
    localStorage.setItem(this.key, JSON.stringify(items));
    this.updateCount();
  },

  add(product, qty = 1) {
    const items = this.get();
    const existing = items.find(i => i.id === product.id);

    if (existing) {
      existing.qty += qty;
    } else {
      items.push({
        id: product.id,
        sku: product.sku,
        name: product.name,
        price: product.price,
        image: product.images ? product.images[0] : product.image,
        category: product.category,
        qty: qty
      });
    }

    this.save(items);
    showToast(`${product.name} added to cart`);
    this.openDrawer();
  },

  remove(id) {
    const items = this.get().filter(i => i.id !== id);
    this.save(items);
    this.renderDrawer();
    this.renderPage();
  },

  updateQty(id, qty) {
    const items = this.get();
    const item = items.find(i => i.id === id);
    if (item) {
      item.qty = Math.max(1, qty);
      this.save(items);
      this.renderDrawer();
      this.renderPage();
    }
  },

  increment(id) {
    const items = this.get();
    const item = items.find(i => i.id === id);
    if (item) {
      item.qty++;
      this.save(items);
      this.renderDrawer();
      this.renderPage();
    }
  },

  decrement(id) {
    const items = this.get();
    const item = items.find(i => i.id === id);
    if (item) {
      item.qty = Math.max(1, item.qty - 1);
      this.save(items);
      this.renderDrawer();
      this.renderPage();
    }
  },

  count() {
    return this.get().reduce((sum, i) => sum + i.qty, 0);
  },

  subtotal() {
    return this.get().reduce((sum, i) => sum + (i.price * i.qty), 0);
  },

  shipping() {
    const sub = this.subtotal();
    if (sub === 0) return 0;
    if (sub >= 75) return 0; // Free shipping over $75
    return 7.99;
  },

  tax() {
    // Colorado sales tax ~7.72% (state + local average)
    return this.subtotal() * 0.0772;
  },

  total() {
    return this.subtotal() + this.shipping() + this.tax();
  },

  clear() {
    localStorage.removeItem(this.key);
    this.updateCount();
  },

  updateCount() {
    const count = this.count();
    document.querySelectorAll('.cart-count').forEach(el => {
      el.textContent = count;
      el.style.display = count > 0 ? 'flex' : 'none';
    });
  },

  openDrawer() {
    const drawer = document.querySelector('.cart-drawer');
    const overlay = document.querySelector('.overlay');
    if (drawer) drawer.classList.add('active');
    if (overlay) overlay.classList.add('active');
    document.body.style.overflow = 'hidden';
    this.renderDrawer();
  },

  closeDrawer() {
    const drawer = document.querySelector('.cart-drawer');
    const overlay = document.querySelector('.overlay');
    if (drawer) drawer.classList.remove('active');
    if (overlay) overlay.classList.remove('active');
    document.body.style.overflow = '';
  },

  renderDrawer() {
    const body = document.querySelector('.cart-drawer-body');
    const footer = document.querySelector('.cart-drawer-footer');
    if (!body) return;

    const items = this.get();

    if (items.length === 0) {
      body.innerHTML = `
        <div class="empty-state">
          <svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"/></svg>
          <h3>Your cart is empty</h3>
          <p>Start building your backyard sanctuary</p>
          <a href="/shop.html" class="btn btn-primary btn-sm">Shop Now</a>
        </div>
      `;
      if (footer) footer.style.display = 'none';
      return;
    }

    body.innerHTML = items.map(item => `
      <div class="cart-item" style="grid-template-columns: 60px 1fr auto; gap:12px; padding:12px 0; border-bottom:1px solid var(--gray-light);">
        <div class="cart-item-img" style="width:60px;height:60px;">
          <img src="${item.image || ''}" alt="${item.name}" onerror="this.style.display='none'">
        </div>
        <div>
          <div class="cart-item-name" style="font-size:0.85rem;">${item.name}</div>
          <div class="cart-item-price" style="font-size:0.85rem;">$${item.price.toFixed(2)}</div>
          <div class="cart-item-qty" style="margin-top:4px;">
            <button onclick="Cart.decrement('${item.id}')" style="width:24px;height:24px;font-size:0.8rem;">-</button>
            <span style="padding:0 8px;font-size:0.8rem;">${item.qty}</span>
            <button onclick="Cart.increment('${item.id}')" style="width:24px;height:24px;font-size:0.8rem;">+</button>
          </div>
        </div>
        <button class="cart-item-remove" onclick="Cart.remove('${item.id}')" style="background:none;border:none;color:var(--gray-medium);cursor:pointer;">
          <svg width="18" height="18" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
        </button>
      </div>
    `).join('');

    if (footer) {
      footer.style.display = 'block';
      const subtotal = this.subtotal();
      const shipping = this.shipping();
      const total = this.total();
      footer.innerHTML = `
        <div class="cart-total">
          <span>Subtotal</span>
          <span>$${subtotal.toFixed(2)}</span>
        </div>
        ${shipping === 0 ? '<p style="font-size:0.8rem;color:var(--sage-green);margin-bottom:8px;">Free shipping applied!</p>' : `<div class="cart-total" style="font-size:0.9rem;"><span>Shipping</span><span>$${shipping.toFixed(2)}</span></div>`}
        <div class="cart-total" style="font-size:0.9rem;">
          <span>Tax (CO)</span>
          <span>$${this.tax().toFixed(2)}</span>
        </div>
        <div class="cart-total" style="border-top:1px solid var(--gray-light);padding-top:12px;font-size:1.2rem;color:var(--forest-green);">
          <span>Total</span>
          <span>$${total.toFixed(2)}</span>
        </div>
        <a href="/checkout.html" class="btn btn-primary" style="width:100%;margin-top:12px;">Checkout</a>
        <a href="/cart.html" class="btn btn-secondary" style="width:100%;margin-top:8px;">View Cart</a>
      `;
    }
  },

  renderPage() {
    // Render cart page if on cart.html
    const cartContainer = document.getElementById('cart-items-container');
    if (!cartContainer) return;

    const items = this.get();

    if (items.length === 0) {
      cartContainer.innerHTML = `
        <div class="empty-state">
          <svg fill="none" stroke="currentColor" viewBox="0 0 24 24" width="64" height="64"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"/></svg>
          <h3>Your cart is empty</h3>
          <p>Start building your backyard sanctuary</p>
          <a href="/shop.html" class="btn btn-primary">Shop Now</a>
        </div>
      `;
      const summary = document.getElementById('cart-summary-container');
      if (summary) summary.style.display = 'none';
      return;
    }

    cartContainer.innerHTML = items.map(item => `
      <div class="cart-item">
        <div class="cart-item-img">
          <img src="${item.image || ''}" alt="${item.name}" onerror="this.style.display='none'">
        </div>
        <div>
          <div class="cart-item-name">${item.name}</div>
          <div class="cart-item-category">${item.category || ''}</div>
        </div>
        <div class="cart-item-price">$${item.price.toFixed(2)}</div>
        <div class="cart-item-qty">
          <button onclick="Cart.decrement('${item.id}')">-</button>
          <span>${item.qty}</span>
          <button onclick="Cart.increment('${item.id}')">+</button>
        </div>
        <button class="cart-item-remove" onclick="Cart.remove('${item.id}')">
          <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6M1 7h22M9 7V4a1 1 0 011-1h4a1 1 0 011 1v3"/></svg>
        </button>
      </div>
    `).join('');

    // Update summary
    const summaryContainer = document.getElementById('cart-summary-container');
    if (summaryContainer) {
      summaryContainer.style.display = 'block';
      summaryContainer.innerHTML = `
        <h3>Order Summary</h3>
        <div class="cart-summary-row"><span>Subtotal (${this.count()} items)</span><span>$${this.subtotal().toFixed(2)}</span></div>
        <div class="cart-summary-row"><span>Shipping</span><span>${this.shipping() === 0 ? 'FREE' : '$' + this.shipping().toFixed(2)}</span></div>
        <div class="cart-summary-row"><span>Tax (CO 7.72%)</span><span>$${this.tax().toFixed(2)}</span></div>
        <div class="cart-summary-row total"><span>Total</span><span>$${this.total().toFixed(2)}</span></div>
        ${this.shipping() > 0 ? `<p style="font-size:0.8rem;color:var(--sage-green);text-align:center;margin-top:12px;">Add $${(75 - this.subtotal()).toFixed(2)} more for FREE shipping!</p>` : ''}
        <a href="/checkout.html" class="btn btn-primary">Proceed to Checkout</a>
        <a href="/shop.html" class="btn btn-secondary" style="margin-top:8px;">Continue Shopping</a>
      `;
    }
  }
};

// Initialize cart on page load
document.addEventListener('DOMContentLoaded', () => {
  Cart.updateCount();

  // Cart drawer toggle
  document.querySelectorAll('[data-cart-toggle]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      Cart.openDrawer();
    });
  });

  // Close drawer
  document.querySelectorAll('.cart-drawer-close, .overlay').forEach(el => {
    el.addEventListener('click', () => Cart.closeDrawer());
  });

  // Render cart page if exists
  Cart.renderPage();
});
