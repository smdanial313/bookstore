// ========== فروشگاه کتاب - افکت‌های جاوااسکریپت ==========

document.addEventListener('DOMContentLoaded', function() {
    
// ========== 1. افکت تایپ در هیرو سکشن ==========
const heroTitle = document.querySelector('.hero-section h1');
if (heroTitle && !heroTitle.hasAttribute('data-typed')) {
    const originalText = heroTitle.innerText;
    heroTitle.setAttribute('data-typed', 'true');
    heroTitle.style.opacity = '0';
    heroTitle.style.visibility = 'visible';
    
    let i = 0;
    heroTitle.innerText = '';
    heroTitle.style.opacity = '1';
    
    function typeWriter() {
        if (i < originalText.length) {
            // اضافه کردن کاراکتر به صورت عادی (فاصله‌ها خودشون میان)
            heroTitle.innerHTML += originalText.charAt(i);
            i++;
            setTimeout(typeWriter, 80);
        }
    }
    
    // شروع تایپ با کمی تأخیر
    setTimeout(typeWriter, 200);
}
    
    // ========== 2. افکت شناور برای کارت‌ها ==========
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px)';
            this.style.transition = 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // ========== 3. دکمه بازگشت به بالا (Back to Top) ==========
    const backToTop = document.createElement('button');
    backToTop.innerHTML = '↑';
    backToTop.id = 'backToTop';
    backToTop.style.cssText = `
        position: fixed;
        bottom: 30px;
        right: 30px;
        width: 50px;
        height: 50px;
        background: linear-gradient(135deg, #8b1e3f 0%, #6b152f 100%);
        color: white;
        border: none;
        border-radius: 50%;
        font-size: 24px;
        font-weight: bold;
        cursor: pointer;
        opacity: 0;
        visibility: hidden;
        transition: all 0.3s ease;
        z-index: 999;
        box-shadow: 0 4px 15px rgba(139, 30, 63, 0.3);
    `;
    
    backToTop.onmouseenter = () => {
        backToTop.style.transform = 'translateY(-5px)';
        backToTop.style.boxShadow = '0 6px 20px rgba(139, 30, 63, 0.5)';
    };
    
    backToTop.onmouseleave = () => {
        backToTop.style.transform = 'translateY(0)';
        backToTop.style.boxShadow = '0 4px 15px rgba(139, 30, 63, 0.3)';
    };
    
    backToTop.onclick = () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    };
    
    document.body.appendChild(backToTop);
    
    window.addEventListener('scroll', function() {
        if (window.scrollY > 300) {
            backToTop.style.opacity = '1';
            backToTop.style.visibility = 'visible';
        } else {
            backToTop.style.opacity = '0';
            backToTop.style.visibility = 'hidden';
        }
    });
    
    // ========== 4. افکت دکمه‌ها (ریپل) ==========
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            ripple.classList.add('ripple');
            
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.width = ripple.style.height = `${size}px`;
            ripple.style.left = `${x}px`;
            ripple.style.top = `${y}px`;
            ripple.style.position = 'absolute';
            ripple.style.background = 'rgba(255, 255, 255, 0.5)';
            ripple.style.borderRadius = '50%';
            ripple.style.transform = 'scale(0)';
            ripple.style.animation = 'ripple 0.6s linear';
            ripple.style.pointerEvents = 'none';
            
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(ripple);
            
            setTimeout(() => ripple.remove(), 600);
        });
    });
    
    // ========== 5. انیمیشن fade-in هنگام اسکرول ==========
    const fadeElements = document.querySelectorAll('.card, .hero-section, .filter-card');
    
    const fadeInObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '0';
                entry.target.style.transform = 'translateY(30px)';
                entry.target.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
                
                setTimeout(() => {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }, 100);
                
                fadeInObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });
    
    fadeElements.forEach(el => fadeInObserver.observe(el));
    
    // ========== 6. افکت جستجو (فیلتر لحظه‌ای با رفع باگ) ==========
    const searchInput = document.querySelector('input[name="search"]');
    if (searchInput) {
        const searchForm = searchInput.closest('form');
        let searchTimeout;
        let isSubmitting = false;
        
        const submitSearch = () => {
            if (isSubmitting) return;
            isSubmitting = true;
            if (searchForm) {
                searchForm.submit();
            }
            setTimeout(() => {
                isSubmitting = false;
            }, 1000);
        };
        
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const searchValue = this.value;
            
            searchTimeout = setTimeout(() => {
                if (searchValue.length === 0 || searchValue.length >= 2) {
                    submitSearch();
                }
            }, 500);
        });
        
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                clearTimeout(searchTimeout);
                submitSearch();
            }
        });
        
        const urlParams = new URLSearchParams(window.location.search);
        const searchQuery = urlParams.get('search');
        if (searchQuery) {
            searchInput.value = searchQuery;
            searchInput.focus();
            searchInput.setSelectionRange(searchQuery.length, searchQuery.length);
        }
    }
    
    // ========== 7. افکت نوار جستجو (بزرگ شدن در فوکوس) ==========
    const searchInputs = document.querySelectorAll('.search-input');
    searchInputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.style.transform = 'scale(1.02)';
            this.style.transition = 'all 0.3s ease';
        });
        
        input.addEventListener('blur', function() {
            this.style.transform = 'scale(1)';
        });
    });
    
    // ========== 8. نوار پیشرفت اسکرول (Progress Bar) ==========
    const progressBar = document.createElement('div');
    progressBar.id = 'scrollProgress';
    progressBar.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 0%;
        height: 4px;
        background: linear-gradient(90deg, #d4af37, #8b1e3f);
        z-index: 10000;
        transition: width 0.1s ease;
        box-shadow: 0 0 5px rgba(212, 175, 55, 0.5);
    `;
    document.body.appendChild(progressBar);
    
    window.addEventListener('scroll', () => {
        const winScroll = document.body.scrollTop || document.documentElement.scrollTop;
        const height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        const scrolled = (winScroll / height) * 100;
        progressBar.style.width = scrolled + '%';
    });
    
    // ========== 9. دارک‌مُود (حالت شب/روز) ==========
    const darkModeToggle = document.createElement('button');
    darkModeToggle.innerHTML = '🌙';
    darkModeToggle.id = 'darkModeToggle';
    darkModeToggle.style.cssText = `
        position: fixed;
        bottom: 100px;
        right: 30px;
        width: 45px;
        height: 45px;
        border-radius: 50%;
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        color: #d4af37;
        border: none;
        font-size: 20px;
        cursor: pointer;
        z-index: 999;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    `;
    
    darkModeToggle.onmouseenter = () => {
        darkModeToggle.style.transform = 'scale(1.1)';
    };
    darkModeToggle.onmouseleave = () => {
        darkModeToggle.style.transform = 'scale(1)';
    };
    
    darkModeToggle.onclick = () => {
        document.body.classList.toggle('dark-mode');
        const isDark = document.body.classList.contains('dark-mode');
        darkModeToggle.innerHTML = isDark ? '☀️' : '🌙';
        localStorage.setItem('darkMode', isDark);
    };
    
    if (localStorage.getItem('darkMode') === 'true') {
        document.body.classList.add('dark-mode');
        darkModeToggle.innerHTML = '☀️';
    }
    
    document.body.appendChild(darkModeToggle);
    
    const darkModeStyle = document.createElement('style');
    darkModeStyle.textContent = `
        body.dark-mode {
            background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 100%);
        }
        body.dark-mode .card {
            background: #1e1e2e;
            color: #e0e0e0;
        }
        body.dark-mode .card-title {
            color: #d4af37;
        }
        body.dark-mode .filter-card {
            background: #1e1e2e;
        }
        body.dark-mode .navbar {
            background: #0a0a15 !important;
        }
        body.dark-mode .footer {
            background: #0a0a15;
        }
        body.dark-mode .container,
        body.dark-mode .hero-section p,
        body.dark-mode .card-text {
            color: #c0c0c0;
        }
    `;
    document.head.appendChild(darkModeStyle);
    
    // ========== 10. پیش‌نمایش تصویر کتاب هنگام هاور ==========
    const bookImages = document.querySelectorAll('.card-img-top');
    const preview = document.createElement('div');
    preview.id = 'imagePreview';
    preview.style.cssText = `
        position: fixed;
        width: 200px;
        height: 280px;
        border-radius: 12px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        background-size: cover;
        background-position: center;
        pointer-events: none;
        z-index: 10000;
        opacity: 0;
        transition: opacity 0.3s ease;
        border: 2px solid #d4af37;
    `;
    document.body.appendChild(preview);
    
    bookImages.forEach(img => {
        img.addEventListener('mouseenter', (e) => {
            if (img.src) {
                preview.style.backgroundImage = `url(${img.src})`;
                preview.style.opacity = '1';
            }
        });
        
        img.addEventListener('mousemove', (e) => {
            preview.style.left = (e.clientX + 20) + 'px';
            preview.style.top = (e.clientY + 20) + 'px';
        });
        
        img.addEventListener('mouseleave', () => {
            preview.style.opacity = '0';
        });
    });
    
    // ========== 11. اسپینر لودینگ برای دکمه‌های ارسال ==========
    const submitBtns = document.querySelectorAll('button[type="submit"]');
    submitBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (this.closest('form') && !this.hasAttribute('data-no-loading')) {
                const originalText = this.innerHTML;
                this.innerHTML = '<span class="spinner"></span> در حال پردازش...';
                this.disabled = true;
                
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.disabled = false;
                }, 2000);
            }
        });
    });
    
    // ========== 12. استایل‌های انیمیشن ==========
    const style = document.createElement('style');
    style.textContent = `
        @keyframes ripple {
            0% {
                transform: scale(0);
                opacity: 0.5;
            }
            100% {
                transform: scale(4);
                opacity: 0;
            }
        }
        
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slideOut {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
        
        .spinner {
            display: inline-block;
            width: 16px;
            height: 16px;
            border: 2px solid rgba(255, 255, 255, 0.3);
            border-radius: 50%;
            border-top-color: white;
            animation: spin 0.6s linear infinite;
            margin-left: 8px;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    `;
    document.head.appendChild(style);
    
    // ========== 13. اعلان دسکتاپ (برای مرورگرهای پشتیبان) ==========
    if ('Notification' in window) {
        if (Notification.permission !== 'granted' && Notification.permission !== 'denied') {
            setTimeout(() => {
                Notification.requestPermission();
            }, 5000);
        }
        
        const justLoggedIn = sessionStorage.getItem('just_logged_in');
        if (justLoggedIn === 'true') {
            if (Notification.permission === 'granted') {
                new Notification('به فروشگاه کتاب خوش آمدید!', {
                    body: 'امیدواریم خرید خوبی داشته باشید.',
                    icon: 'https://cdn-icons-png.flaticon.com/512/1674/1674712.png'
                });
            }
            sessionStorage.removeItem('just_logged_in');
        }
    }
});