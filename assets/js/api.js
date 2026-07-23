/**
 * WildHaven API Layer
 * Backend-ready interface. Currently uses local data.
 * Switch baseURL when backend is deployed.
 */

const WildHavenAPI = {
  // Change this when backend is ready
  baseURL: '/api/v1',
  useLocalData: true,

  endpoints: {
    products: '/products',
    product: '/products/{id}',
    categories: '/categories',
    cart: '/cart',
    checkout: '/checkout',
    login: '/auth/login',
    register: '/auth/register',
    user: '/user/profile',
    orders: '/user/orders',
    search: '/search',
    newsletter: '/newsletter/subscribe',
    contact: '/contact',
    reviews: '/products/{id}/reviews'
  },

  // Generic request method
  async request(endpoint, options = {}) {
    if (this.useLocalData) {
      return this.localRequest(endpoint, options);
    }
    const url = this.baseURL + endpoint;
    const config = {
      headers: { 'Content-Type': 'application/json' },
      ...options
    };
    if (options.body) {
      config.body = JSON.stringify(options.body);
    }
    const response = await fetch(url, config);
    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }
    return response.json();
  },

  // Local data fallback
  async localRequest(endpoint, options) {
    // Simulate network delay
    await new Promise(r => setTimeout(r, 100));

    // Route to local data handlers
    if (endpoint.startsWith('/products') && options.method === 'GET' || !options.method) {
      if (endpoint === '/products') {
        return this.getAllProducts();
      }
      const match = endpoint.match(/\/products\/(.+)/);
      if (match) {
        return this.getProduct(match[1]);
      }
    }

    if (endpoint === '/categories') {
      return this.getCategories();
    }

    if (endpoint === '/cart' && options.method === 'POST') {
      return { success: true, message: 'Added to cart' };
    }

    if (endpoint === '/checkout' && options.method === 'POST') {
      return { success: true, orderId: 'WH' + Date.now() };
    }

    if (endpoint === '/auth/login' && options.method === 'POST') {
      return { success: true, token: 'demo_token', user: { email: options.body.email, name: 'WildHaven Customer' } };
    }

    if (endpoint === '/auth/register' && options.method === 'POST') {
      return { success: true, token: 'demo_token', user: { email: options.body.email, name: options.body.name } };
    }

    if (endpoint === '/newsletter/subscribe' && options.method === 'POST') {
      return { success: true, message: 'Subscribed successfully' };
    }

    if (endpoint === '/contact' && options.method === 'POST') {
      return { success: true, message: 'Message sent' };
    }

    return { success: false, message: 'Endpoint not found' };
  },

  // Product methods
  async getAllProducts() {
    if (!window._productCache) {
      const response = await fetch('/data/products.json');
      window._productCache = await response.json();
    }
    return window._productCache;
  },

  async getProduct(id) {
    const products = await this.getAllProducts();
    return products.find(p => p.id === id || p.sku === id);
  },

  async getCategories() {
    const products = await this.getAllProducts();
    const cats = {};
    products.forEach(p => {
      if (!cats[p.category]) {
        cats[p.category] = { name: p.category, slug: p.categorySlug, count: 0, subcategories: {} };
      }
      cats[p.category].count++;
      if (p.subcategory) {
        if (!cats[p.category].subcategories[p.subcategory]) {
          cats[p.category].subcategories[p.subcategory] = { name: p.subcategory, count: 0 };
        }
        cats[p.category].subcategories[p.subcategory].count++;
      }
    });
    return Object.values(cats);
  },

  // Public API methods
  products(params = {}) {
    let query = '/products';
    const qs = new URLSearchParams(params).toString();
    if (qs) query += '?' + qs;
    return this.request(query, { method: 'GET' });
  },

  product(id) {
    return this.request(this.endpoints.product.replace('{id}', id), { method: 'GET' });
  },

  categories() {
    return this.request(this.endpoints.categories, { method: 'GET' });
  },

  login(email, password) {
    return this.request(this.endpoints.login, {
      method: 'POST',
      body: { email, password }
    });
  },

  register(name, email, password) {
    return this.request(this.endpoints.register, {
      method: 'POST',
      body: { name, email, password }
    });
  },

  checkout(data) {
    return this.request(this.endpoints.checkout, {
      method: 'POST',
      body: data
    });
  },

  subscribeNewsletter(email) {
    return this.request(this.endpoints.newsletter, {
      method: 'POST',
      body: { email }
    });
  },

  contact(data) {
    return this.request(this.endpoints.contact, {
      method: 'POST',
      body: data
    });
  }
};

// Export for module use
if (typeof module !== 'undefined' && module.exports) {
  module.exports = WildHavenAPI;
}
