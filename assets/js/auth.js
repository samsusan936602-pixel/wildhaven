/**
 * WildHaven - Authentication Logic
 * Uses localStorage for demo. Backend-ready via WildHavenAPI.
 */

const Auth = {
  key: 'wildhaven_user',

  isLoggedIn() {
    return !!localStorage.getItem(this.key);
  },

  getUser() {
    try {
      return JSON.parse(localStorage.getItem(this.key));
    } catch {
      return null;
    }
  },

  async login(email, password) {
    // Backend-ready: calls WildHavenAPI.login
    try {
      const result = await WildHavenAPI.login(email, password);
      if (result.success) {
        localStorage.setItem(this.key, JSON.stringify({
          email: result.user.email,
          name: result.user.name,
          token: result.token
        }));
        return { success: true };
      }
      return { success: false, message: result.message || 'Login failed' };
    } catch (err) {
      // Fallback for demo
      if (email && password) {
        localStorage.setItem(this.key, JSON.stringify({
          email,
          name: email.split('@')[0],
          token: 'demo_token'
        }));
        return { success: true };
      }
      return { success: false, message: 'Login failed' };
    }
  },

  async register(name, email, password) {
    try {
      const result = await WildHavenAPI.register(name, email, password);
      if (result.success) {
        localStorage.setItem(this.key, JSON.stringify({
          email: result.user.email,
          name: result.user.name,
          token: result.token
        }));
        return { success: true };
      }
      return { success: false, message: result.message || 'Registration failed' };
    } catch (err) {
      if (name && email && password) {
        localStorage.setItem(this.key, JSON.stringify({
          email,
          name,
          token: 'demo_token'
        }));
        return { success: true };
      }
      return { success: false, message: 'Registration failed' };
    }
  },

  logout() {
    localStorage.removeItem(this.key);
    window.location.href = '/index.html';
  },

  requireAuth() {
    if (!this.isLoggedIn()) {
      window.location.href = '/login.html?redirect=' + encodeURIComponent(window.location.pathname);
      return false;
    }
    return true;
  },

  updateUI() {
    const user = this.getUser();
    const loginLink = document.querySelector('[data-auth-link]');
    const accountLink = document.querySelector('[data-account-link]');

    if (loginLink) {
      if (user) {
        loginLink.textContent = 'Logout';
        loginLink.href = '#';
        loginLink.addEventListener('click', (e) => {
          e.preventDefault();
          this.logout();
        });
      } else {
        loginLink.textContent = 'Login';
        loginLink.href = '/login.html';
      }
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  Auth.updateUI();

  // Login form
  const loginForm = document.getElementById('login-form');
  if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const email = loginForm.querySelector('[name="email"]').value;
      const password = loginForm.querySelector('[name="password"]').value;

      const btn = loginForm.querySelector('button[type="submit"]');
      btn.textContent = 'Signing in...';
      btn.disabled = true;

      const result = await Auth.login(email, password);

      if (result.success) {
        showToast('Welcome back!');
        const params = new URLSearchParams(window.location.search);
        const redirect = params.get('redirect') || '/account.html';
        setTimeout(() => window.location.href = redirect, 1000);
      } else {
        showToast(result.message || 'Login failed', 'error');
        btn.textContent = 'Sign In';
        btn.disabled = false;
      }
    });
  }

  // Register form
  const registerForm = document.getElementById('register-form');
  if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = registerForm.querySelector('[name="name"]').value;
      const email = registerForm.querySelector('[name="email"]').value;
      const password = registerForm.querySelector('[name="password"]').value;
      const confirm = registerForm.querySelector('[name="confirm_password"]');

      if (confirm && password !== confirm.value) {
        showToast('Passwords do not match', 'error');
        return;
      }

      const btn = registerForm.querySelector('button[type="submit"]');
      btn.textContent = 'Creating account...';
      btn.disabled = true;

      const result = await Auth.register(name, email, password);

      if (result.success) {
        showToast('Account created! Welcome to WildHaven');
        setTimeout(() => window.location.href = '/account.html', 1500);
      } else {
        showToast(result.message || 'Registration failed', 'error');
        btn.textContent = 'Create Account';
        btn.disabled = false;
      }
    });
  }
});
