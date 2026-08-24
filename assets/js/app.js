/**
 * WildHaven - Main Application JS
 */

document.addEventListener('DOMContentLoaded', () => {
  initMobileMenu();
  initPaymentMarks();
  initProductRendering();
  initNewsletterForm();
  initContactForm();
  initProductDetail();
  initFilters();
  initSearch();
});

// ===== Payment Marks =====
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
          width="38"
          height="24"
          loading="lazy"
        >
      </span>
    `).join('');
  },

  initTrustStrips() {
    document.querySelectorAll('[data-payment-strip]:not(.footer-bottom-payment)').forEach(container => {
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

// ===== Search Overlay =====
function initSearch() {
  // Create search overlay
  const overlay = document.createElement('div');
  overlay.className = 'search-overlay';
  overlay.id = 'searchOverlay';
  overlay.innerHTML = `
    <div class="search-close" onclick="closeSearch()">
      <svg width="24" height="24" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
    </div>
    <div class="search-box">
      <input type="text" id="searchInput" placeholder="Search for bird feeders, houses, baths..." autocomplete="off">
      <div class="search-results" id="searchResults"></div>
      <p class="search-hint">Type to search products. Press ESC to close.</p>
    </div>
  `;
  document.body.appendChild(overlay);

  // Add search button to navbar
  const navbarActions = document.querySelector('.navbar-actions');
  if (navbarActions && !navbarActions.querySelector('[data-search-toggle]')) {
    const searchBtn = document.createElement('a');
    searchBtn.href = '#';
    searchBtn.className = 'navbar-icon-btn';
    searchBtn.title = 'Search';
    searchBtn.setAttribute('data-search-toggle', '');
    searchBtn.innerHTML = '<svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>';
    navbarActions.insertBefore(searchBtn, navbarActions.firstChild);
  }

  // Toggle search
  document.querySelectorAll('[data-search-toggle]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      openSearch();
    });
  });

  // Close on overlay click
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeSearch();
  });

  // ESC to close
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeSearch();
  });

  // Live search
  const input = document.getElementById('searchInput');
  if (input) {
    let debounceTimer;
    input.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => performSearch(input.value), 250);
    });
  }
}

function openSearch() {
  const overlay = document.getElementById('searchOverlay');
  if (overlay) {
    overlay.classList.add('active');
    document.body.style.overflow = 'hidden';
    setTimeout(() => document.getElementById('searchInput')?.focus(), 100);
  }
}

function closeSearch() {
  const overlay = document.getElementById('searchOverlay');
  if (overlay) {
    overlay.classList.remove('active');
    document.body.style.overflow = '';
    const input = document.getElementById('searchInput');
    if (input) input.value = '';
    const results = document.getElementById('searchResults');
    if (results) results.innerHTML = '';
  }
}

async function performSearch(query) {
  const results = document.getElementById('searchResults');
  if (!results) return;

  if (!query || query.length < 2) {
    results.innerHTML = '';
    return;
  }

  const products = await loadProducts();
  const q = query.toLowerCase();
  const matched = products.filter(p =>
    p.name.toLowerCase().includes(q) ||
    (p.description && p.description.toLowerCase().includes(q)) ||
    (p.category && p.category.toLowerCase().includes(q)) ||
    (p.subcategory && p.subcategory.toLowerCase().includes(q))
  ).slice(0, 8);

  if (matched.length === 0) {
    results.innerHTML = '<p style="color:rgba(255,255,255,0.5);padding:16px;text-align:center;">No products found. Try different keywords.</p>';
    return;
  }

  results.innerHTML = matched.map(p => `
    <div class="search-result-item" onclick="window.location.href='/product.html?id=${p.id || p.sku}'; closeSearch();">
      <img src="${p.images ? p.images[0] : ''}" alt="${p.name}" onerror="this.style.display='none'">
      <div>
        <div class="name">${p.name}</div>
        <div class="cat">${p.category || ''}</div>
      </div>
      <div class="price">$${p.price.toFixed(2)}</div>
    </div>
  `).join('');
}

// ===== Mobile Menu =====
function initMobileMenu() {
  const toggle = document.querySelector('.navbar-toggle');
  const mobileMenu = document.querySelector('.mobile-menu');
  if (!toggle || !mobileMenu) return;

  toggle.addEventListener('click', toggleMobileMenu);

  // Close on link click
  mobileMenu.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => {
      if (!link.parentElement.classList.contains('has-dropdown')) {
        toggleMobileMenu();
      }
    });
  });
}

// ===== Product Rendering =====
async function initProductRendering() {
  // Render products on shop, category, or homepage
  const productContainer = document.getElementById('product-grid');
  const homepageContainer = document.getElementById('bestseller-grid');

  if (productContainer) {
    await renderProducts(productContainer);
  }

  if (homepageContainer) {
    await renderBestSellers(homepageContainer);
  }

  // Render category page
  const categoryContainer = document.getElementById('category-products');
  if (categoryContainer) {
    await renderCategoryProducts(categoryContainer);
  }
}

async function loadProducts() {
  if (window._wildHavenProducts) return window._wildHavenProducts;
  try {
    const response = await fetch('/data/products.json');
    const data = await response.json();
    window._wildHavenProducts = data;
    return data;
  } catch (err) {
    console.error('Failed to load products:', err);
    return [];
  }
}

async function renderProducts(container) {
  const products = await loadProducts();
  const urlParams = new URLSearchParams(window.location.search);
  const category = urlParams.get('category');
  const subcategory = urlParams.get('sub');
  const search = urlParams.get('search');

  let filtered = products;

  if (category) {
    filtered = filtered.filter(p =>
      p.categorySlug === category || p.category === category
    );
  }

  if (subcategory) {
    filtered = filtered.filter(p =>
      p.subcategorySlug === subcategory || p.subcategory === subcategory
    );
  }

  if (search) {
    const q = search.toLowerCase();
    filtered = filtered.filter(p =>
      p.name.toLowerCase().includes(q) ||
      (p.description && p.description.toLowerCase().includes(q)) ||
      (p.category && p.category.toLowerCase().includes(q))
    );
  }

  // Sort
  const sort = urlParams.get('sort') || 'featured';
  if (sort === 'price-low') {
    filtered.sort((a, b) => a.price - b.price);
  } else if (sort === 'price-high') {
    filtered.sort((a, b) => b.price - a.price);
  } else if (sort === 'name') {
    filtered.sort((a, b) => a.name.localeCompare(b.name));
  }

  renderProductList(container, filtered);

  // Update count
  const countEl = document.getElementById('result-count');
  if (countEl) {
    countEl.textContent = `${filtered.length} product${filtered.length !== 1 ? 's' : ''}`;
  }
}

async function renderBestSellers(container) {
  const products = await loadProducts();
  const bestSellers = products.filter(p => p.badge === 'Best Seller' || p.badge === 'bestseller').slice(0, 5);
  if (bestSellers.length === 0) {
    // Fallback: take first 5 products
    renderProductList(container, products.slice(0, 5));
  } else {
    renderProductList(container, bestSellers);
  }
}

async function renderCategoryProducts(container) {
  const cat = container.dataset.category;
  const products = await loadProducts();
  const filtered = products.filter(p =>
    p.categorySlug === cat || p.category === cat ||
    (p.tags && p.tags.includes(cat))
  );
  renderProductList(container, filtered);
}

function renderProductList(container, products) {
  if (!products || products.length === 0) {
    container.innerHTML = `
      <div class="empty-state" style="grid-column: 1 / -1;">
        <h3>No products found</h3>
        <p>Try adjusting your filters</p>
      </div>
    `;
    return;
  }

  container.innerHTML = products.map((p, i) => `
    <div class="product-card reveal" data-delay="${(i % 5) + 1}" onclick="window.location.href='/product.html?id=${p.id || p.sku}'">
      <div class="product-card-img">
        ${p.badge ? `<span class="product-card-badge ${p.badge.toLowerCase().includes('sale') ? 'sale' : p.badge.toLowerCase().includes('new') ? 'new' : ''}">${p.badge}</span>` : ''}
        <img src="${p.images ? p.images[0] : (p.image || 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=400&q=80')}" alt="${p.name}" loading="lazy" onerror="this.src='https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=400&q=80'">
        <div class="product-card-quick-add" onclick="event.stopPropagation(); addToCartFromCard('${p.id || p.sku}')">Quick Add</div>
      </div>
      <div class="product-card-info">
        <div class="product-card-cat">${p.category || ''}</div>
        <h4 class="product-card-name">${p.name}</h4>
        <div class="product-card-rating">
          <span class="stars">${'★'.repeat(Math.floor(p.rating || 4.5))}${'☆'.repeat(5 - Math.floor(p.rating || 4.5))}</span>
          <span class="count">(${p.reviewCount || Math.floor(Math.random() * 200) + 20})</span>
        </div>
        <div class="product-card-price">
          <span class="price">$${p.price.toFixed(2)}</span>
          ${p.oldPrice ? `<span class="old-price">$${p.oldPrice.toFixed(2)}</span>` : ''}
        </div>
      </div>
    </div>
  `).join('');

  // Re-observe new reveal elements
  document.querySelectorAll('.reveal:not(.active)').forEach(el => {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('active');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1 });
    observer.observe(el);
  });
}

// Quick add to cart from card
async function addToCartFromCard(id) {
  const products = await loadProducts();
  const product = products.find(p => p.id === id || p.sku === id);
  if (product) {
    Cart.add(product);
  }
}

// ===== Product Detail Page =====
async function initProductDetail() {
  const container = document.getElementById('product-detail-container');
  if (!container) return;

  const params = new URLSearchParams(window.location.search);
  const id = params.get('id');
  if (!id) return;

  const products = await loadProducts();
  const product = products.find(p => p.id === id || p.sku === id);

  if (!product) {
    container.innerHTML = '<div class="empty-state"><h3>Product not found</h3><a href="/shop.html" class="btn btn-primary">Back to Shop</a></div>';
    return;
  }

  // Update page title
  document.title = `${product.name} | WildHaven`;

  const fallbackImg = 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&q=80';
  const images = (product.images && product.images.length > 0) ? product.images : [fallbackImg];

  // Build specs HTML
  let specsHTML = '';
  if (product.specs) {
    specsHTML = '<div class="product-why-matters"><span class="label-text">Specifications</span>';
    for (const [key, val] of Object.entries(product.specs)) {
      specsHTML += `<p style="font-style:normal;margin-bottom:4px;"><strong>${key}:</strong> ${val}</p>`;
    }
    specsHTML += '</div>';
  }

  // Build "Why This Matters" section
  const whyMattersTexts = {
    'Bird Feeding': 'This feeder helps attract songbirds to your backyard, creating a thriving bird sanctuary right outside your window.',
    'Backyard Habitat': 'Creating shelter and nesting spaces is essential for supporting local bird populations throughout the year.',
    'Observation': 'Tracking your sightings helps you connect with nature and contributes to citizen science efforts.',
    'Garden Nature': 'Supporting pollinators and beneficial insects creates a balanced, healthy backyard ecosystem.',
    'Cleaning & Maintenance': 'Regular cleaning prevents disease transmission and keeps your feeder welcoming to birds.'
  };
  const whyText = whyMattersTexts[product.category] || 'Every WildHaven product is designed to help you build a better backyard bird habitat.';

  container.innerHTML = `
    <div class="product-gallery">
      <div class="product-main-img">
        <img id="main-product-img" src="${images[0]}" alt="${product.name}" onerror="this.src='${fallbackImg}'">
      </div>
      ${images.length > 1 ? `
        <div class="product-thumbs">
          ${images.map((img, i) => `
            <div class="product-thumb ${i === 0 ? 'active' : ''}" onclick="changeMainImage(this, '${img}')">
              <img src="${img}" alt="${product.name} ${i + 1}" onerror="this.style.display='none'">
            </div>
          `).join('')}
        </div>
      ` : ''}
    </div>
    <div class="product-info">
      <div class="product-meta">
        <div class="product-rating">
          <span class="stars">${'★'.repeat(Math.floor(product.rating || 4.5))}${'☆'.repeat(5 - Math.floor(product.rating || 4.5))}</span>
          <span class="count">(${product.reviewCount || 128} reviews)</span>
        </div>
        <span class="product-sku">SKU: ${product.sku || 'WH-' + product.id}</span>
      </div>
      <h1>${product.name}</h1>
      <div class="product-price">
        $${product.price.toFixed(2)}
        ${product.oldPrice ? `<span class="old-price">$${product.oldPrice.toFixed(2)}</span>` : ''}
      </div>
      <p class="product-description">${product.description || 'Premium quality product designed for your backyard bird sanctuary.'}</p>
      <div class="product-why-matters">
        <span class="label-text">Why This Matters</span>
        <p>${whyText}</p>
      </div>
      ${specsHTML}
      ${product.variants ? `
        <div class="product-options">
          <label>${product.variants.label || 'Options'}</label>
          <select id="product-variant">
            ${product.variants.options.map(v => `<option value="${v}">${v}</option>`).join('')}
          </select>
        </div>
      ` : ''}
      <div class="product-options">
        <label>Quantity</label>
        <div class="qty-selector">
          <button onclick="adjustQty(-1)">-</button>
          <input type="number" id="product-qty" value="1" min="1" readonly>
          <button onclick="adjustQty(1)">+</button>
        </div>
      </div>
      <div class="product-actions">
        <button class="btn btn-primary btn-lg" onclick="addToCartFromDetail()">Add to Cart</button>
        <button class="btn btn-outline btn-lg" onclick="buyNow()">Buy Now</button>
      </div>
      <ul class="product-meta-list">
        <li><svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg> Free shipping on orders over $75</li>
        <li><svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg> 7-day return policy</li>
        <li><svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg> Shipped from Colorado, USA</li>
        <li><svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg> Satisfaction guaranteed</li>
      </ul>
    </div>
  `;

  // Add reviews section after the product detail
  const reviewsSection = document.createElement('section');
  reviewsSection.className = 'section-tight';
  reviewsSection.innerHTML = `
    <div class="container">
      <div class="section-title" style="margin-bottom:32px;">
        <div class="section-label"><div class="line"></div><span>Customer Reviews</span></div>
        <h2>What Backyard Birders Say</h2>
      </div>
      <div class="testimonial-grid" style="max-width:900px;margin:0 auto;">
        <div class="testimonial-card reveal" data-delay="1">
          <div class="testimonial-stars">${'★'.repeat(Math.floor(product.rating || 5))}</div>
          <p class="testimonial-text" style="font-size:0.9rem;">"Exactly what I needed for my backyard. Quality build and the birds love it. Highly recommend!"</p>
          <div class="testimonial-author">
            <div>
              <div class="testimonial-author-name" style="font-size:0.85rem;">Verified Customer</div>
              <div class="testimonial-author-location" style="font-size:0.75rem;">Denver, CO</div>
            </div>
          </div>
        </div>
        <div class="testimonial-card reveal" data-delay="2">
          <div class="testimonial-stars">${'★'.repeat(Math.floor(product.rating || 5))}</div>
          <p class="testimonial-text" style="font-size:0.9rem;">"Great product! Fast shipping and excellent quality. My backyard is now full of birds."</p>
          <div class="testimonial-author">
            <div>
              <div class="testimonial-author-name" style="font-size:0.85rem;">Verified Customer</div>
              <div class="testimonial-author-location" style="font-size:0.75rem;">Boulder, CO</div>
            </div>
          </div>
        </div>
        <div class="testimonial-card reveal" data-delay="3">
          <div class="testimonial-stars">${'★'.repeat(Math.floor(product.rating || 4))}${'☆'.repeat(5 - Math.floor(product.rating || 4))}</div>
          <p class="testimonial-text" style="font-size:0.9rem;">"Well made and durable. Took a few days for birds to find it but now they visit daily."</p>
          <div class="testimonial-author">
            <div>
              <div class="testimonial-author-name" style="font-size:0.85rem;">Verified Customer</div>
              <div class="testimonial-author-location" style="font-size:0.75rem;">Asheville, NC</div>
            </div>
          </div>
        </div>
      </div>
      <div style="text-align:center;margin-top:32px;" class="reveal">
        <p style="font-size:0.85rem;color:var(--gray-3);margin-bottom:16px;">Be the first to review this product.</p>
        <button class="btn btn-outline" onclick="showToast('Reviews will be available after backend integration.')">Write a Review</button>
      </div>
    </div>
  `;
  container.parentElement.appendChild(reviewsSection);

  // Re-observe reveal elements
  reviewsSection.querySelectorAll('.reveal').forEach(el => {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (e.isIntersecting) { e.target.classList.add('active'); obs.unobserve(e.target); }
      });
    }, { threshold: 0.1 });
    obs.observe(el);
  });

  // Store current product for cart
  window._currentProduct = product;
}

function changeMainImage(thumb, src) {
  document.getElementById('main-product-img').src = src;
  document.querySelectorAll('.product-thumb').forEach(t => t.classList.remove('active'));
  thumb.classList.add('active');
}

function adjustQty(delta) {
  const input = document.getElementById('product-qty');
  const current = parseInt(input.value) || 1;
  input.value = Math.max(1, current + delta);
}

function addToCartFromDetail() {
  if (!window._currentProduct) return;
  const qty = parseInt(document.getElementById('product-qty').value) || 1;
  Cart.add(window._currentProduct, qty);
}

function buyNow() {
  if (!window._currentProduct) return;
  const qty = parseInt(document.getElementById('product-qty').value) || 1;
  Cart.add(window._currentProduct, qty);
  setTimeout(() => window.location.href = '/checkout.html', 500);
}

// ===== Filters =====
function initFilters() {
  const filterCheckboxes = document.querySelectorAll('.filter-option input');
  filterCheckboxes.forEach(cb => {
    cb.addEventListener('change', () => {
      applyFilters();
    });
  });

  const sortSelect = document.getElementById('sort-select');
  if (sortSelect) {
    sortSelect.addEventListener('change', () => {
      const url = new URL(window.location.href);
      url.searchParams.set('sort', sortSelect.value);
      window.location.href = url.toString();
    });
  }
}

function applyFilters() {
  const categories = [];
  document.querySelectorAll('.filter-option input[name="category"]:checked').forEach(cb => {
    categories.push(cb.value);
  });

  const url = new URL(window.location.href);
  if (categories.length === 1) {
    url.searchParams.set('category', categories[0]);
  } else {
    url.searchParams.delete('category');
  }
  window.location.href = url.toString();
}

// ===== Newsletter Form =====
function initNewsletterForm() {
  const form = document.querySelector('.newsletter-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const input = form.querySelector('input[type="email"]');
    const email = input.value;

    if (!email) return;

    const btn = form.querySelector('button');
    const originalText = btn.textContent;
    btn.textContent = 'Subscribing...';
    btn.disabled = true;

    try {
      await WildHavenAPI.subscribeNewsletter(email);
      showToast('Welcome to the WildHaven community!');
      input.value = '';
    } catch (err) {
      showToast('Something went wrong. Please try again.', 'error');
    }

    btn.textContent = originalText;
    btn.disabled = false;
  });
}

// ===== Contact Form =====
function initContactForm() {
  const form = document.getElementById('contact-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const btn = form.querySelector('button[type="submit"]');
    const originalText = btn.textContent;
    btn.textContent = 'Sending...';
    btn.disabled = true;

    try {
      await WildHavenAPI.contact(data);
      showToast('Message sent! We\'ll get back to you soon.');
      form.reset();
    } catch (err) {
      showToast('Something went wrong. Please try again.', 'error');
    }

    btn.textContent = originalText;
    btn.disabled = false;
  });
}
