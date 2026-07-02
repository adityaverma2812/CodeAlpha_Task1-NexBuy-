document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initCartHandlers();
});

/* ==========================================================================
   THEME MANAGER (DARK / LIGHT MODE)
   ========================================================================== */
function initTheme() {
    const themeToggle = document.getElementById("theme-toggle");
    if (!themeToggle) return;
    
    // Check localStorage or default to system preference
    const savedTheme = localStorage.getItem("theme");
    const systemPrefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    
    let activeTheme = "light";
    if (savedTheme === "dark" || (!savedTheme && systemPrefersDark)) {
        activeTheme = "dark";
    }
    
    setTheme(activeTheme);
    
    themeToggle.addEventListener("click", () => {
        const currentTheme = document.documentElement.getAttribute("data-theme");
        const nextTheme = currentTheme === "dark" ? "light" : "dark";
        setTheme(nextTheme);
    });
}

function setTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
    
    const themeToggle = document.getElementById("theme-toggle");
    if (themeToggle) {
        const icon = themeToggle.querySelector("i");
        if (theme === "dark") {
            icon.className = "fa-solid fa-sun rotate-spin";
            themeToggle.title = "Switch to Light Mode";
        } else {
            icon.className = "fa-solid fa-moon rotate-spin";
            themeToggle.title = "Switch to Dark Mode";
        }
        
        // Remove the spin class after the animation finishes so it can be re-applied next time
        setTimeout(() => {
            icon.classList.remove("rotate-spin");
        }, 600);
    }
}

/* ==========================================================================
   CART OPERATIONS & AJAX UPDATES
   ========================================================================== */
function initCartHandlers() {
    // 1. Core catalog and cart-page buttons
    const updateButtons = document.querySelectorAll(".update-cart");
    updateButtons.forEach(button => {
        button.addEventListener("click", function(e) {
            e.preventDefault();
            const productId = this.dataset.product;
            const action = this.dataset.action;
            
            if (!isAuthenticated) {
                showToast("Please log in to manage your shopping cart.", "error");
                // Redirect user to login page, preserving their path if possible
                setTimeout(() => {
                    const currentPath = window.location.pathname;
                    window.location.href = `/login/?next=${encodeURIComponent(currentPath)}`;
                }, 1200);
                return;
            }
            
            updateUserOrder(productId, action);
        });
    });

    // 2. Product Detail Page Add to Cart
    const detailAddBtn = document.getElementById("detail-add-btn");
    if (detailAddBtn) {
        detailAddBtn.addEventListener("click", function(e) {
            e.preventDefault();
            const productId = this.dataset.product;
            const qtyInput = document.getElementById("detail-qty-input");
            const quantity = parseInt(qtyInput.value) || 1;
            
            if (!isAuthenticated) {
                showToast("Please log in to add items to your cart.", "error");
                setTimeout(() => {
                    window.location.href = `/login/?next=${encodeURIComponent(window.location.pathname)}`;
                }, 1200);
                return;
            }

            // Perform multiple additions sequentially (or wait for each to complete)
            addMultipleItems(productId, quantity);
        });
    }
}

async function addMultipleItems(productId, count) {
    showToast(`Adding ${count} item(s) to cart...`, "info");
    
    let lastResponseData = null;
    let success = true;

    try {
        for (let i = 0; i < count; i++) {
            const data = await sendCartUpdateRequest(productId, 'add');
            lastResponseData = data;
        }
    } catch (error) {
        console.error(error);
        success = false;
        showToast(error.message || "An error occurred during addition.", "error");
    }

    if (success && lastResponseData) {
        updateNavbarBadge(lastResponseData.cart_items);
        showToast(`Successfully added ${count} item(s) to your cart.`, "success");
    }
}

function updateUserOrder(productId, action) {
    sendCartUpdateRequest(productId, action)
    .then(data => {
        // Show success alert
        showToast(data.message, "success");
        
        // Update general navigation indicators
        updateNavbarBadge(data.cart_items);
        
        // Update DOM elements if currently viewing the cart page
        updateCartPageDOM(productId, data);
    })
    .catch(error => {
        console.error("Cart update error:", error);
        showToast(error.message || "Could not update cart.", "error");
    });
}

function sendCartUpdateRequest(productId, action) {
    const url = "/update_item/";
    
    return fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken,
        },
        body: JSON.stringify({
            'productId': productId,
            'action': action
        })
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => { throw err; });
        }
        return response.json();
    });
}

function updateNavbarBadge(count) {
    const badge = document.getElementById("cart-badge");
    if (!badge) return;
    
    badge.innerText = count;
    if (count === 0) {
        badge.classList.add("hidden");
    } else {
        badge.classList.remove("hidden");
        // Trigger a bounce animation by toggling a CSS class and forcing reflow
        badge.classList.remove("badge-pop");
        void badge.offsetWidth; // Force layout recalculation
        badge.classList.add("badge-pop");
    }
}

function updateCartPageDOM(productId, data) {
    // Check if we are on the cart page
    const qtyDisplay = document.getElementById(`qty-display-${productId}`);
    if (!qtyDisplay) return;
    
    const rowTotal = document.getElementById(`item-total-${productId}`);
    const subtotalDisplay = document.getElementById("summary-subtotal");
    const totalDisplay = document.getElementById("summary-total");
    const rowElement = document.getElementById(`cart-item-row-${productId}`);
    
    // Update item quantity display
    if (data.item_quantity <= 0) {
        // Fade out and remove row
        if (rowElement) {
            rowElement.style.opacity = "0.3";
            rowElement.style.transform = "translateX(-20px)";
            setTimeout(() => {
                rowElement.remove();
                checkEmptyCartState(data.cart_items);
            }, 300);
        }
    } else {
        qtyDisplay.innerText = data.item_quantity;
        if (rowTotal) {
            rowTotal.innerText = `$${parseFloat(data.item_total).toFixed(2)}`;
        }
    }
    
    // Update summary panels
    if (subtotalDisplay) {
        subtotalDisplay.innerText = `$${parseFloat(data.cart_total).toFixed(2)}`;
    }
    if (totalDisplay) {
        totalDisplay.innerText = `$${parseFloat(data.cart_total).toFixed(2)}`;
    }
}

function checkEmptyCartState(cartCount) {
    if (cartCount === 0) {
        const cartContentWrapper = document.getElementById("cart-content-wrapper");
        if (cartContentWrapper) {
            // Replace cart view with empty state HTML dynamically
            cartContentWrapper.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon"><i class="fa-solid fa-basket-shopping"></i></div>
                    <h2>Your Shopping Cart is Empty</h2>
                    <p>Looks like you haven't added any products to your cart yet. Visit our catalog to find premium products.</p>
                    <a href="/" class="btn btn-primary-gradient">Explore Products</a>
                </div>
            `;
        }
    }
}

/* ==========================================================================
   TOAST NOTIFICATION ENGINE
   ========================================================================== */
function showToast(message, type = "success") {
    const container = document.getElementById("toast-container");
    if (!container) return;
    
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    
    // Resolve icon
    let iconClass = "fa-solid fa-circle-check";
    if (type === "error") {
        iconClass = "fa-solid fa-circle-exclamation";
    } else if (type === "info") {
        iconClass = "fa-solid fa-circle-info";
    }
    
    toast.innerHTML = `
        <span class="toast-icon"><i class="${iconClass}"></i></span>
        <div class="toast-content">${message}</div>
        <button class="toast-close">&times;</button>
    `;
    
    // Add close button event listener
    const closeBtn = toast.querySelector(".toast-close");
    closeBtn.addEventListener("click", () => {
        dismissToast(toast);
    });
    
    container.appendChild(toast);
    
    // Auto dismiss after 4 seconds
    const timer = setTimeout(() => {
        dismissToast(toast);
    }, 4000);
    
    toast.dataset.timerId = timer;
}

function dismissToast(toast) {
    if (toast.classList.contains("fade-out")) return;
    
    clearTimeout(toast.dataset.timerId);
    toast.classList.add("fade-out");
    
    // Remove element from DOM after CSS transition finishes
    toast.addEventListener("transitionend", () => {
        toast.remove();
    });
}
