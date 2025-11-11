// FutureStore Frontend JavaScript
class FutureStore {
    constructor() {
        this.apiUrl = 'http://localhost:5000/api';
        this.token = localStorage.getItem('token');
        this.cart = JSON.parse(localStorage.getItem('cart')) || [];
        this.currentUser = null;
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkAuth();
        this.loadProducts();
        this.updateCartUI();
    }

    setupEventListeners() {
        // Navigation
        document.addEventListener('click', (e) => {
            if (e.target.matches('[data-page]')) {
                e.preventDefault();
                this.showPage(e.target.dataset.page);
            }
        });

        // Auth forms
        const loginForm = document.getElementById('loginForm');
        const registerForm = document.getElementById('registerForm');
        const paymentForm = document.getElementById('paymentForm');
        
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }
        
        if (registerForm) {
            registerForm.addEventListener('submit', (e) => this.handleRegister(e));
        }

        if (paymentForm) {
            paymentForm.addEventListener('submit', (e) => this.handlePayment(e));
        }

        // Card number formatting
        document.addEventListener('input', (e) => {
            if (e.target.id === 'cardNumber') {
                this.formatCardNumber(e.target);
            } else if (e.target.id === 'expiryDate') {
                this.formatExpiryDate(e.target);
            }
        });

        // Logout
        document.addEventListener('click', (e) => {
            if (e.target.matches('#logoutBtn')) {
                this.logout();
            }
        });
    }

    async checkAuth() {
        if (this.token) {
            try {
                // Verify token is still valid by making a test request
                const response = await fetch(`${this.apiUrl}/orders/`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                
                if (response.ok) {
                    this.updateAuthUI(true);
                } else {
                    this.logout();
                }
            } catch (error) {
                this.logout();
            }
        } else {
            this.updateAuthUI(false);
        }
    }

    updateAuthUI(isLoggedIn) {
        const authButtons = document.querySelector('.auth-buttons');
        const userSection = document.querySelector('.user-section');
        
        if (isLoggedIn) {
            authButtons.innerHTML = `
                <button id="logoutBtn" class="btn btn-secondary">Logout</button>
                <a href="#" data-page="orders" class="btn btn-primary">My Orders</a>
            `;
        } else {
            authButtons.innerHTML = `
                <a href="#" data-page="login" class="btn btn-secondary">Login</a>
                <a href="#" data-page="register" class="btn btn-primary">Register</a>
            `;
        }
    }

    async handleLogin(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        
        try {
            const response = await fetch(`${this.apiUrl}/users/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    email: formData.get('email'),
                    password: formData.get('password')
                })
            });

            const data = await response.json();
            
            if (response.ok) {
                this.token = data.token;
                localStorage.setItem('token', this.token);
                this.updateAuthUI(true);
                this.showPage('home');
                this.showAlert('Login successful!', 'success');
            } else {
                this.showAlert(data.error, 'error');
            }
        } catch (error) {
            this.showAlert('Login failed. Please try again.', 'error');
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        
        try {
            const response = await fetch(`${this.apiUrl}/users/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username: formData.get('username'),
                    email: formData.get('email'),
                    password: formData.get('password')
                })
            });

            const data = await response.json();
            
            if (response.ok) {
                this.showAlert('Registration successful! Please login.', 'success');
                this.showPage('login');
            } else {
                this.showAlert(data.error, 'error');
            }
        } catch (error) {
            this.showAlert('Registration failed. Please try again.', 'error');
        }
    }

    logout() {
        this.token = null;
        localStorage.removeItem('token');
        this.updateAuthUI(false);
        this.showPage('home');
        this.showAlert('Logged out successfully', 'success');
    }

    async loadProducts() {
        try {
            const response = await fetch(`${this.apiUrl}/products/`);
            const products = await response.json();
            
            this.renderProducts(products);
        } catch (error) {
            console.error('Failed to load products:', error);
        }
    }

    renderProducts(products, containerId = 'productsGrid') {
        const productsGrid = document.getElementById(containerId);
        if (!productsGrid) return;

        productsGrid.innerHTML = products.map(product => `
            <div class="product-card">
                ${product.image_url ? `<img src="${product.image_url}" alt="${product.name}" class="product-image" onerror="this.style.display='none'">` : ''}
                <div class="product-content">
                    <h3>${product.name}</h3>
                    <div class="product-price">$${product.price.toFixed(2)}</div>
                    <p class="product-description">${product.description}</p>
                    <p class="product-stock">Stock: ${product.stock} available</p>
                    <div class="product-category" style="font-size: 0.9rem; color: #888; margin-bottom: 1rem;">${product.category}</div>
                    <button onclick="app.addToCart('${product.id}')" class="btn btn-primary" style="width: 100%;">
                        Add to Cart
                    </button>
                </div>
            </div>
        `).join('');
    }

    addToCart(productId) {
        if (!this.token) {
            this.showAlert('Please login to add items to cart', 'error');
            return;
        }

        const existingItem = this.cart.find(item => item.product_id === productId);
        
        if (existingItem) {
            existingItem.quantity += 1;
        } else {
            this.cart.push({ product_id: productId, quantity: 1 });
        }
        
        localStorage.setItem('cart', JSON.stringify(this.cart));
        this.updateCartUI();
        this.showAlert('Item added to cart!', 'success');
    }

    updateCartUI() {
        const cartCount = document.getElementById('cartCount');
        if (cartCount) {
            const totalItems = this.cart.reduce((sum, item) => sum + item.quantity, 0);
            cartCount.textContent = totalItems;
        }
    }

    async checkout() {
        if (!this.token) {
            this.showAlert('Please login to checkout', 'error');
            return;
        }

        if (this.cart.length === 0) {
            this.showAlert('Your cart is empty', 'error');
            return;
        }

        try {
            const response = await fetch(`${this.apiUrl}/orders/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${this.token}`
                },
                body: JSON.stringify({
                    products: this.cart
                })
            });

            const data = await response.json();
            
            if (response.ok) {
                this.cart = [];
                localStorage.removeItem('cart');
                this.updateCartUI();
                this.showAlert('Order placed successfully!', 'success');
                this.showPage('orders');
            } else {
                this.showAlert(data.error, 'error');
            }
        } catch (error) {
            this.showAlert('Checkout failed. Please try again.', 'error');
        }
    }

    showPage(page) {
        // Hide all pages
        document.querySelectorAll('.page').forEach(p => p.classList.add('hidden'));
        
        // Show requested page
        const targetPage = document.getElementById(`${page}Page`);
        if (targetPage) {
            targetPage.classList.remove('hidden');
        }

        // Load page-specific data
        if (page === 'orders' && this.token) {
            this.loadOrders();
        } else if (page === 'products') {
            this.loadAllProducts();
        } else if (page === 'cart') {
            this.renderCart();
        }
    }

    async loadAllProducts() {
        try {
            const response = await fetch(`${this.apiUrl}/products/`);
            const products = await response.json();
            
            this.renderProducts(products, 'allProductsGrid');
        } catch (error) {
            console.error('Failed to load products:', error);
        }
    }

    async renderCart() {
        const cartContainer = document.getElementById('cartItems');
        const cartTotal = document.getElementById('cartTotal');
        
        if (!cartContainer || !cartTotal) return;

        if (this.cart.length === 0) {
            cartContainer.innerHTML = '<p class="text-center">Your cart is empty</p>';
            cartTotal.textContent = 'Total: $0.00';
            return;
        }

        try {
            // Fetch product details for cart items
            let total = 0;
            let cartHTML = '';

            for (const item of this.cart) {
                const response = await fetch(`${this.apiUrl}/products/${item.product_id}`);
                const product = await response.json();
                
                const subtotal = product.price * item.quantity;
                total += subtotal;

                cartHTML += `
                    <div class="cart-item">
                        <div style="display: flex; align-items: center; gap: 1rem;">
                            ${product.image_url ? `<img src="${product.image_url}" alt="${product.name}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 8px;">` : ''}
                            <div>
                                <h4>${product.name}</h4>
                                <p>$${product.price.toFixed(2)} each</p>
                            </div>
                        </div>
                        <div style="display: flex; align-items: center; gap: 1rem;">
                            <div style="display: flex; align-items: center; gap: 0.5rem;">
                                <button onclick="app.updateCartQuantity('${item.product_id}', ${item.quantity - 1})" class="btn btn-secondary" style="padding: 0.25rem 0.5rem;">-</button>
                                <span>${item.quantity}</span>
                                <button onclick="app.updateCartQuantity('${item.product_id}', ${item.quantity + 1})" class="btn btn-secondary" style="padding: 0.25rem 0.5rem;">+</button>
                            </div>
                            <span style="font-weight: bold;">$${subtotal.toFixed(2)}</span>
                            <button onclick="app.removeFromCart('${item.product_id}')" class="btn btn-secondary" style="padding: 0.25rem 0.5rem; background: #dc3545;">×</button>
                        </div>
                    </div>
                `;
            }

            cartContainer.innerHTML = cartHTML;
            cartTotal.textContent = `Total: $${total.toFixed(2)}`;
        } catch (error) {
            console.error('Failed to render cart:', error);
        }
    }

    updateCartQuantity(productId, newQuantity) {
        if (newQuantity <= 0) {
            this.removeFromCart(productId);
            return;
        }

        const item = this.cart.find(item => item.product_id === productId);
        if (item) {
            item.quantity = newQuantity;
            localStorage.setItem('cart', JSON.stringify(this.cart));
            this.updateCartUI();
            this.renderCart();
        }
    }

    removeFromCart(productId) {
        this.cart = this.cart.filter(item => item.product_id !== productId);
        localStorage.setItem('cart', JSON.stringify(this.cart));
        this.updateCartUI();
        this.renderCart();
        this.showAlert('Item removed from cart', 'success');
    }

    async showPaymentForm() {
        if (!this.token) {
            this.showAlert('Please login to checkout', 'error');
            return;
        }

        if (this.cart.length === 0) {
            this.showAlert('Your cart is empty', 'error');
            return;
        }

        // Calculate total and prepare order summary
        let total = 0;
        let summaryHTML = '<h3>Order Summary</h3>';

        try {
            for (const item of this.cart) {
                const response = await fetch(`${this.apiUrl}/products/${item.product_id}`);
                const product = await response.json();
                
                const subtotal = product.price * item.quantity;
                total += subtotal;

                summaryHTML += `
                    <div class="summary-item">
                        <span>${product.name} x${item.quantity}</span>
                        <span>$${subtotal.toFixed(2)}</span>
                    </div>
                `;
            }

            summaryHTML += `
                <div class="summary-item">
                    <span>Total</span>
                    <span>$${total.toFixed(2)}</span>
                </div>
            `;

            document.getElementById('orderSummary').innerHTML = summaryHTML;
            document.getElementById('paymentTotal').textContent = `$${total.toFixed(2)}`;
            
            this.showPage('payment');
        } catch (error) {
            this.showAlert('Failed to load order summary', 'error');
        }
    }

    async handlePayment(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        
        // Basic validation
        const cardNumber = formData.get('cardNumber').replace(/\s/g, '');
        const expiryDate = formData.get('expiryDate');
        const cvv = formData.get('cvv');
        
        if (cardNumber.length < 13 || cardNumber.length > 19) {
            this.showAlert('Please enter a valid card number', 'error');
            return;
        }

        if (!/^\d{2}\/\d{2}$/.test(expiryDate)) {
            this.showAlert('Please enter a valid expiry date (MM/YY)', 'error');
            return;
        }

        if (cvv.length < 3 || cvv.length > 4) {
            this.showAlert('Please enter a valid CVV', 'error');
            return;
        }

        // Simulate payment processing
        this.showAlert('Processing payment...', 'success');
        
        try {
            // Create the order
            const response = await fetch(`${this.apiUrl}/orders/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${this.token}`
                },
                body: JSON.stringify({
                    products: this.cart,
                    payment_details: {
                        card_name: formData.get('cardName'),
                        card_last_four: cardNumber.slice(-4),
                        billing_address: formData.get('billingAddress')
                    }
                })
            });

            const data = await response.json();
            
            if (response.ok) {
                // Clear cart
                this.cart = [];
                localStorage.removeItem('cart');
                this.updateCartUI();
                
                this.showAlert('Payment successful! Order placed.', 'success');
                this.showPage('orders');
            } else {
                this.showAlert(data.error || 'Payment failed', 'error');
            }
        } catch (error) {
            this.showAlert('Payment processing failed. Please try again.', 'error');
        }
    }

    formatCardNumber(input) {
        let value = input.value.replace(/\s/g, '').replace(/[^0-9]/gi, '');
        let formattedValue = value.match(/.{1,4}/g)?.join(' ') || value;
        input.value = formattedValue;
    }

    formatExpiryDate(input) {
        let value = input.value.replace(/\D/g, '');
        if (value.length >= 2) {
            value = value.substring(0, 2) + '/' + value.substring(2, 4);
        }
        input.value = value;
    }

    async loadOrders() {
        try {
            const response = await fetch(`${this.apiUrl}/orders/`, {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });
            
            const orders = await response.json();
            this.renderOrders(orders);
        } catch (error) {
            console.error('Failed to load orders:', error);
        }
    }

    renderOrders(orders) {
        const ordersContainer = document.getElementById('ordersContainer');
        if (!ordersContainer) return;

        if (orders.length === 0) {
            ordersContainer.innerHTML = '<p class="text-center">No orders found. <a href="#" data-page="products">Start shopping!</a></p>';
            return;
        }

        ordersContainer.innerHTML = orders.map(order => `
            <div class="product-card">
                <div class="product-content">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                        <h3>Order #${order.id.toString().padStart(6, '0')}</h3>
                        <span class="order-status status-${order.status}">${order.status}</span>
                    </div>
                    <p><strong>Total:</strong> $${order.total_amount.toFixed(2)}</p>
                    <p><strong>Date:</strong> ${new Date(order.created_at).toLocaleDateString('en-US', {
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                    })}</p>
                    <div class="order-items" style="margin-top: 1rem;">
                        <h4 style="margin-bottom: 0.5rem; color: #666;">Items:</h4>
                        ${order.products.map(item => `
                            <div class="cart-item" style="padding: 0.5rem 0; border-bottom: 1px solid #f0f0f0;">
                                <span>${item.name} x${item.quantity}</span>
                                <span>$${(item.price * item.quantity).toFixed(2)}</span>
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
        `).join('');
    }

    showAlert(message, type) {
        const alertContainer = document.getElementById('alertContainer');
        if (!alertContainer) return;

        const alert = document.createElement('div');
        alert.className = `alert alert-${type}`;
        alert.textContent = message;
        
        alertContainer.appendChild(alert);
        
        setTimeout(() => {
            alert.remove();
        }, 5000);
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new FutureStore();
});