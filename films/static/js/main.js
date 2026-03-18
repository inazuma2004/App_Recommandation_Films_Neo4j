// ============================================
// CINEMATCH - PREMIUM JAVASCRIPT
// Enhanced UI Interactions & Animations
// ============================================

document.addEventListener('DOMContentLoaded', function () {
    console.log('✅ CineMatch Premium JS Loaded');

    // Initialize all modules
    initBootstrap();
    initFormValidation();
    initInteractions();
    initAnimations();
    initSearch();
    initScrollEffects();
    initCardAnimations();
});

// ============================================
// 1. BOOTSTRAP INITIALIZATION
// ============================================

function initBootstrap() {
    // Initialize tooltips
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipTriggerList.forEach(tooltipTriggerEl => {
        new bootstrap.Tooltip(tooltipTriggerEl, {
            boundary: 'window'
        });
    });

    // Initialize popovers
    const popoverTriggerList = document.querySelectorAll('[data-bs-toggle="popover"]');
    popoverTriggerList.forEach(popoverTriggerEl => {
        new bootstrap.Popover(popoverTriggerEl);
    });
}

// ============================================
// 2. FORM VALIDATION
// ============================================

function initFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');

    forms.forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();

                // Shake animation on invalid
                form.classList.add('shake');
                setTimeout(() => form.classList.remove('shake'), 500);
            }
            form.classList.add('was-validated');
        }, false);
    });

    // Real-time validation feedback
    const inputs = document.querySelectorAll('.form-control');
    inputs.forEach(input => {
        input.addEventListener('blur', function () {
            if (this.checkValidity()) {
                this.classList.remove('is-invalid');
                this.classList.add('is-valid');
            } else if (this.value) {
                this.classList.remove('is-valid');
                this.classList.add('is-invalid');
            }
        });
    });
}

// ============================================
// 3. INTERACTIONS
// ============================================

function initInteractions() {
    // Delete confirmation
    const deleteButtons = document.querySelectorAll('[data-confirm]');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function (e) {
            const message = this.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });

    // Auto-dismiss alerts
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) {
                alert.classList.add('fade-out');
                setTimeout(() => bsAlert.close(), 300);
            }
        }, 5000);
    });

    // Button ripple effect
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', function (e) {
            const ripple = document.createElement('span');
            ripple.classList.add('ripple');

            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);

            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = (e.clientX - rect.left - size / 2) + 'px';
            ripple.style.top = (e.clientY - rect.top - size / 2) + 'px';

            this.appendChild(ripple);

            setTimeout(() => ripple.remove(), 600);
        });
    });

    // Like buttons
    initLikeButtons();
}

// ============================================
// 4. LIKE BUTTONS
// ============================================

function initLikeButtons() {
    const likeButtons = document.querySelectorAll('.like-btn');

    likeButtons.forEach(btn => {
        btn.addEventListener('click', function (e) {
            // Add heart animation
            const heart = document.createElement('i');
            heart.className = 'fas fa-heart floating-heart';
            heart.style.position = 'absolute';
            heart.style.left = '50%';
            heart.style.top = '50%';
            heart.style.transform = 'translate(-50%, -50%)';
            heart.style.color = '#ef4444';
            heart.style.fontSize = '2rem';
            heart.style.opacity = '1';
            heart.style.transition = 'all 0.5s ease';
            heart.style.pointerEvents = 'none';
            heart.style.zIndex = '1000';

            this.style.position = 'relative';
            this.appendChild(heart);

            setTimeout(() => {
                heart.style.opacity = '0';
                heart.style.transform = 'translate(-50%, -150%)';
            }, 100);

            setTimeout(() => heart.remove(), 600);
        });
    });
}

// ============================================
// 5. SEARCH FUNCTIONALITY
// ============================================

function initSearch() {
    const searchInputs = document.querySelectorAll('#globalSearch, #globalSearchMobile');
    const dropdown = document.getElementById('searchDropdown');

    if (!dropdown) return;

    let debounceTimer;

    searchInputs.forEach(input => {
        input.addEventListener('input', function () {
            clearTimeout(debounceTimer);
            const query = this.value.trim().toLowerCase();

            if (query.length < 2) {
                dropdown.classList.remove('active');
                return;
            }

            debounceTimer = setTimeout(() => {
                performSearch(query);
            }, 300);
        });

        input.addEventListener('focus', function () {
            if (this.value.trim().length >= 2) {
                dropdown.classList.add('active');
            }
        });
    });

    // Close dropdown on outside click
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.search-container')) {
            dropdown.classList.remove('active');
        }
    });

    // Keyboard navigation
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            dropdown.classList.remove('active');
            searchInputs.forEach(input => input.blur());
        }
    });
}

function performSearch(query) {
    const dropdown = document.getElementById('searchDropdown');

    // Get all film cards on the page
    const filmCards = document.querySelectorAll('.film-card');
    const results = [];

    filmCards.forEach(card => {
        const title = card.querySelector('.card-title');
        if (title && title.textContent.toLowerCase().includes(query)) {
            const link = card.querySelector('a[href*="film"]');
            const img = card.querySelector('img');

            results.push({
                type: 'film',
                title: title.textContent,
                href: link ? link.href : '#',
                image: img ? img.src : null
            });
        }
    });

    displaySearchResults(results, query);
}

function displaySearchResults(results, query) {
    const dropdown = document.getElementById('searchDropdown');

    if (results.length === 0) {
        dropdown.innerHTML = `
            <div class="search-no-results">
                <i class="fas fa-search mb-2" style="font-size: 2rem; opacity: 0.3;"></i>
                <p class="mb-0">Aucun résultat pour "${query}"</p>
            </div>
        `;
    } else {
        let html = '<div class="search-category">Films trouvés</div>';

        results.slice(0, 5).forEach(result => {
            html += `
                <a href="${result.href}" class="search-result text-decoration-none">
                    ${result.image ?
                    `<img src="${result.image}" alt="${result.title}">` :
                    '<div style="width:40px;height:55px;background:#333;border-radius:4px;display:flex;align-items:center;justify-content:center;"><i class="fas fa-film text-muted"></i></div>'
                }
                    <div class="search-result-info">
                        <h6 class="mb-0">${result.title}</h6>
                        <small><i class="fas fa-film me-1"></i>Film</small>
                    </div>
                </a>
            `;
        });

        dropdown.innerHTML = html;
    }

    dropdown.classList.add('active');
}

// ============================================
// 6. SCROLL EFFECTS
// ============================================

function initScrollEffects() {
    // Navbar shadow on scroll
    const navbar = document.querySelector('.navbar');

    if (navbar) {
        window.addEventListener('scroll', function () {
            if (window.scrollY > 50) {
                navbar.style.boxShadow = '0 4px 30px rgba(0, 0, 0, 0.5)';
            } else {
                navbar.style.boxShadow = 'none';
            }
        });
    }

    // Scroll to top button
    createScrollToTop();

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;

            const target = document.querySelector(targetId);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

function createScrollToTop() {
    const btn = document.createElement('button');
    btn.innerHTML = '<i class="fas fa-chevron-up"></i>';
    btn.className = 'scroll-to-top';
    btn.style.cssText = `
        position: fixed;
        bottom: 30px;
        right: 30px;
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: linear-gradient(135deg, #a3e635 0%, #84cc16 100%);
        color: #0a0a0a;
        border: none;
        cursor: pointer;
        opacity: 0;
        visibility: hidden;
        transform: translateY(20px);
        transition: all 0.3s ease;
        z-index: 999;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        box-shadow: 0 4px 20px rgba(163, 230, 53, 0.3);
    `;

    document.body.appendChild(btn);

    window.addEventListener('scroll', function () {
        if (window.scrollY > 500) {
            btn.style.opacity = '1';
            btn.style.visibility = 'visible';
            btn.style.transform = 'translateY(0)';
        } else {
            btn.style.opacity = '0';
            btn.style.visibility = 'hidden';
            btn.style.transform = 'translateY(20px)';
        }
    });

    btn.addEventListener('click', function () {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });

    btn.addEventListener('mouseenter', function () {
        this.style.transform = 'translateY(-5px) scale(1.1)';
    });

    btn.addEventListener('mouseleave', function () {
        this.style.transform = 'translateY(0) scale(1)';
    });
}

// ============================================
// 7. CARD ANIMATIONS
// ============================================

function initCardAnimations() {
    // Intersection Observer for fade-in animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting) {
                setTimeout(() => {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }, index * 50);
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Observe film cards
    const cards = document.querySelectorAll('.film-card, .card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px)';
        card.style.transition = 'all 0.5s cubic-bezier(0.4, 0, 0.2, 1)';
        card.style.transitionDelay = `${index * 0.05}s`;
        observer.observe(card);
    });

    // Movie poster hover zoom
    const filmCards = document.querySelectorAll('.film-card');
    filmCards.forEach(card => {
        const poster = card.querySelector('.film-poster');
        if (poster) {
            card.addEventListener('mouseenter', () => {
                poster.style.transform = 'scale(1.1)';
            });
            card.addEventListener('mouseleave', () => {
                poster.style.transform = 'scale(1)';
            });
        }
    });
}

// ============================================
// 8. ANIMATIONS
// ============================================

function initAnimations() {
    // Add stagger class to card grids
    const cardGrids = document.querySelectorAll('.row.g-4, .row.g-3');
    cardGrids.forEach(grid => {
        if (grid.querySelector('.film-card')) {
            grid.classList.add('stagger-children');
        }
    });

    // Page transition
    document.body.classList.add('page-loaded');

    // Hero section parallax
    const hero = document.querySelector('.hero-section');
    if (hero) {
        window.addEventListener('scroll', function () {
            const scrolled = window.scrollY;
            hero.style.backgroundPosition = `center ${scrolled * 0.3}px`;
        });
    }
}

// ============================================
// 9. UTILITY FUNCTIONS
// ============================================

// Show notification toast
function showNotification(message, type = 'success') {
    const icons = {
        success: 'fa-check-circle',
        danger: 'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };

    const alertHTML = `
        <div class="alert alert-${type} alert-dismissible fade show animate-fade-in-down" role="alert" style="position: fixed; top: 80px; right: 20px; z-index: 1050; min-width: 300px; box-shadow: 0 8px 32px rgba(0,0,0,0.4);">
            <i class="fas ${icons[type] || icons.info}"></i>
            <span>${message}</span>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;

    document.body.insertAdjacentHTML('beforeend', alertHTML);

    const alert = document.body.lastElementChild;
    setTimeout(() => {
        alert.classList.add('fade-out');
        setTimeout(() => alert.remove(), 300);
    }, 5000);
}

// Loading spinner
function showLoader(target) {
    const loader = document.createElement('div');
    loader.className = 'loader-overlay';
    loader.innerHTML = `
        <div class="spinner-border text-primary" role="status" style="width: 3rem; height: 3rem;">
            <span class="visually-hidden">Chargement...</span>
        </div>
    `;
    loader.style.cssText = `
        position: absolute;
        inset: 0;
        background: rgba(10, 10, 10, 0.8);
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: inherit;
        z-index: 100;
    `;

    if (target) {
        target.style.position = 'relative';
        target.appendChild(loader);
    }

    return loader;
}

function hideLoader(loader) {
    if (loader) {
        loader.style.opacity = '0';
        setTimeout(() => loader.remove(), 300);
    }
}

// Format date
function formatDate(dateString) {
    const options = {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    };
    return new Date(dateString).toLocaleDateString('fr-FR', options);
}

// Debounce function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ============================================
// 10. EXPORT FUNCTIONS
// ============================================

window.CineMatch = {
    showNotification,
    showLoader,
    hideLoader,
    formatDate,
    debounce
};

// ============================================
// 11. ADDITIONAL STYLES (CSS-in-JS)
// ============================================

const additionalStyles = document.createElement('style');
additionalStyles.textContent = `
    /* Ripple effect */
    .btn .ripple {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: scale(0);
        animation: rippleEffect 0.6s linear;
        pointer-events: none;
    }
    
    @keyframes rippleEffect {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    /* Shake animation */
    .shake {
        animation: shakeAnim 0.5s ease;
    }
    
    @keyframes shakeAnim {
        0%, 100% { transform: translateX(0); }
        10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
        20%, 40%, 60%, 80% { transform: translateX(5px); }
    }
    
    /* Fade out */
    .fade-out {
        opacity: 0 !important;
        transform: translateY(-10px) !important;
    }
    
    /* Page loaded animation */
    body.page-loaded {
        animation: pageLoad 0.5s ease;
    }
    
    @keyframes pageLoad {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* Floating heart animation */
    .floating-heart {
        animation: floatUp 0.5s ease forwards;
    }
    
    @keyframes floatUp {
        to {
            opacity: 0;
            transform: translate(-50%, -150%) scale(1.5);
        }
    }
    
    /* Valid input glow */
    .form-control.is-valid {
        border-color: #a3e635 !important;
        box-shadow: 0 0 10px rgba(163, 230, 53, 0.2) !important;
    }
    
    .form-control.is-valid:focus {
        box-shadow: 0 0 15px rgba(163, 230, 53, 0.3) !important;
    }
`;

document.head.appendChild(additionalStyles);