// BloodLink Portal - JavaScript Functions

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialize Application
function initializeApp() {
    initPasswordToggles();
    initFormValidation();
    initAnimations();
    initMobileMenu();
    updateStats();
}

// Password Toggle Functionality
function initPasswordToggles() {
    const toggleButtons = document.querySelectorAll('.toggle-password');
    
    toggleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const input = this.parentElement.querySelector('input');
            const icon = this.querySelector('i');
            
            if (input.type === 'password') {
                input.type = 'text';
                icon.classList.remove('fa-eye');
                icon.classList.add('fa-eye-slash');
            } else {
                input.type = 'password';
                icon.classList.remove('fa-eye-slash');
                icon.classList.add('fa-eye');
            }
        });
    });
}

// Form Validation
function initFormValidation() {
    // Registration form validation
    const registerForm = document.querySelector('form[method="post"]');
    if (registerForm && registerForm.querySelector('#confirm_password')) {
        registerForm.addEventListener('submit', validateRegistration);
    }

    // Age validation for DOB
    const dobInput = document.querySelector('#dob');
    if (dobInput) {
        dobInput.addEventListener('change', validateAge);
    }

    // Real-time validation
    const inputs = document.querySelectorAll('input[required], select[required]');
    inputs.forEach(input => {
        input.addEventListener('blur', validateField);
        input.addEventListener('input', clearError);
    });
}

// Validate Registration Form
function validateRegistration(e) {
    const password = document.getElementById('password');
    const confirmPassword = document.getElementById('confirm_password');
    
    if (password && confirmPassword) {
        if (password.value !== confirmPassword.value) {
            e.preventDefault();
            showError(confirmPassword, 'Passwords do not match!');
            return false;
        }
        
        if (password.value.length < 6) {
            e.preventDefault();
            showError(password, 'Password must be at least 6 characters long!');
            return false;
        }
    }
    
    return true;
}

// Validate Age
function validateAge() {
    const dob = new Date(this.value);
    const today = new Date();
    let age = today.getFullYear() - dob.getFullYear();
    const monthDiff = today.getMonth() - dob.getMonth();
    
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
        age--;
    }
    
    if (age < 18) {
        showError(this, 'You must be at least 18 years old to register as a blood donor.');
        this.value = '';
        return false;
    }
    
    if (age > 65) {
        showError(this, 'Donors must be under 65 years old.');
        this.value = '';
        return false;
    }
    
    clearError(this);
    return true;
}

// Validate Individual Field
function validateField() {
    const value = this.value.trim();
    
    if (this.hasAttribute('required') && !value) {
        showError(this, 'This field is required.');
        return false;
    }
    
    if (this.type === 'email' && value) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) {
            showError(this, 'Please enter a valid email address.');
            return false;
        }
    }
    
    if (this.type === 'tel' && value) {
        const phoneRegex = /^\+?[\d\s\-\(\)]{10,}$/;
        if (!phoneRegex.test(value)) {
            showError(this, 'Please enter a valid phone number.');
            return false;
        }
    }
    
    clearError(this);
    return true;
}

// Show Error Message
function showError(input, message) {
    clearError(input);
    
    input.classList.add('error');
    input.style.borderColor = '#ef4444';
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.style.color = '#ef4444';
    errorDiv.style.fontSize = '0.875rem';
    errorDiv.style.marginTop = '0.25rem';
    errorDiv.textContent = message;
    
    input.parentElement.parentElement.appendChild(errorDiv);
}

// Clear Error Message
function clearError(input) {
    if (typeof input === 'object' && input.target) {
        input = input.target;
    }
    
    input.classList.remove('error');
    input.style.borderColor = '';
    
    const errorMessage = input.parentElement.parentElement.querySelector('.error-message');
    if (errorMessage) {
        errorMessage.remove();
    }
}

// Initialize Animations
function initAnimations() {
    // Animate elements on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    const elementsToAnimate = document.querySelectorAll(
        '.feature-card, .donor-card, .request-card, .stat-card'
    );
    
    elementsToAnimate.forEach(el => {
        observer.observe(el);
    });
    
    // Floating elements animation
    createFloatingElements();
}

// Create Floating Elements
function createFloatingElements() {
    const heroSection = document.querySelector('.hero');
    if (!heroSection) return;
    
    const icons = ['fas fa-heart', 'fas fa-hand-holding-heart', 'fas fa-heartbeat', 'fas fa-plus-circle'];
    
    setInterval(() => {
        const icon = document.createElement('div');
        icon.className = 'floating-drop';
        icon.innerHTML = `<i class="${icons[Math.floor(Math.random() * icons.length)]}"></i>`;
        icon.style.cssText = `
            position: absolute;
            left: ${Math.random() * 100}%;
            color: var(--primary);
            opacity: 0.1;
            font-size: 1.5rem;
            animation: floatUp 4s linear forwards;
            pointer-events: none;
            z-index: -1;
        `;
        
        heroSection.appendChild(icon);
        
        // Remove after animation
        setTimeout(() => {
            if (icon.parentNode) {
                icon.parentNode.removeChild(icon);
            }
        }, 4000);
    }, 2000);
    
    // Add CSS for floating animation
    if (!document.querySelector('#floating-animation')) {
        const style = document.createElement('style');
        style.id = 'floating-animation';
        style.textContent = `
            @keyframes floatUp {
                0% {
                    transform: translateY(100vh) rotate(0deg);
                    opacity: 0;
                }
                10% {
                    opacity: 0.1;
                }
                90% {
                    opacity: 0.1;
                }
                100% {
                    transform: translateY(-100px) rotate(360deg);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
    }
}

// Mobile Menu
function initMobileMenu() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;
    
    // Add mobile menu toggle for very small screens
    if (window.innerWidth <= 480) {
        const navLinks = navbar.querySelector('.nav-links');
        const toggleBtn = document.createElement('button');
        toggleBtn.innerHTML = '<i class="fas fa-bars"></i>';
        toggleBtn.className = 'mobile-menu-toggle';
        toggleBtn.style.cssText = `
            background: none;
            border: none;
            color: white;
            font-size: 1.2rem;
            cursor: pointer;
            display: none;
        `;
        
        navbar.appendChild(toggleBtn);
        
        toggleBtn.addEventListener('click', () => {
            navLinks.style.display = navLinks.style.display === 'none' ? 'flex' : 'none';
        });
        
        // Show toggle button on small screens
        if (window.innerWidth <= 480) {
            toggleBtn.style.display = 'block';
            navLinks.style.display = 'none';
        }
    }
}

// Update Statistics
function updateStats() {
    const statNumbers = document.querySelectorAll('.stat-number');
    
    statNumbers.forEach(stat => {
        const finalValue = parseInt(stat.textContent.replace(/,/g, ''));
        const increment = Math.ceil(finalValue / 50);
        let currentValue = 0;
        
        const updateNumber = () => {
            currentValue += increment;
            if (currentValue >= finalValue) {
                currentValue = finalValue;
            }
            
            stat.textContent = currentValue.toLocaleString();
            
            if (currentValue < finalValue) {
                setTimeout(updateNumber, 50);
            }
        };
        
        // Start animation when element is visible
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    updateNumber();
                    observer.unobserve(entry.target);
                }
            });
        });
        
        observer.observe(stat);
    });
}

// Utility Functions
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--${type});
        color: white;
        padding: 1rem 1.5rem;
        border-radius: var(--radius);
        box-shadow: var(--shadow-lg);
        z-index: 1000;
        animation: slideIn 0.3s ease-out;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-in forwards';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 5000);
    
    // Add CSS for notification animations
    if (!document.querySelector('#notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            @keyframes slideIn {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
            @keyframes slideOut {
                from { transform: translateX(0); opacity: 1; }
                to { transform: translateX(100%); opacity: 0; }
            }
        `;
        document.head.appendChild(style);
    }
}

// Contact Functions
function contactDonor(phone) {
    if (confirm(`Call ${phone}?`)) {
        window.location.href = `tel:${phone}`;
    }
}

function shareDonorInfo(donorInfo) {
    if (navigator.share) {
        navigator.share({
            title: 'Blood Donor Information',
            text: `Blood donor available: ${donorInfo.name} - ${donorInfo.bloodGroup}`,
            url: window.location.href
        });
    } else {
        // Fallback for browsers without native sharing
        const shareText = `Blood donor available: ${donorInfo.name} - ${donorInfo.bloodGroup}\nContact: ${donorInfo.phone}`;
        if (navigator.clipboard) {
            navigator.clipboard.writeText(shareText);
            showNotification('Donor information copied to clipboard!', 'success');
        }
    }
}

// Search Enhancement
function enhanceSearch() {
    const searchForm = document.querySelector('.search-form');
    if (!searchForm) return;
    
    const inputs = searchForm.querySelectorAll('input, select');
    
    inputs.forEach(input => {
        input.addEventListener('input', debounce(() => {
            if (input.value.length > 2) {
                // Could implement live search here
                console.log('Searching for:', input.value);
            }
        }, 500));
    });
}

// Debounce Function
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

// Blood Type Compatibility
function getCompatibleBloodTypes(bloodType) {
    const compatibility = {
        'O-': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
        'O+': ['O+', 'A+', 'B+', 'AB+'],
        'A-': ['A-', 'A+', 'AB-', 'AB+'],
        'A+': ['A+', 'AB+'],
        'B-': ['B-', 'B+', 'AB-', 'AB+'],
        'B+': ['B+', 'AB+'],
        'AB-': ['AB-', 'AB+'],
        'AB+': ['AB+']
    };
    
    return compatibility[bloodType] || [];
}

// Initialize enhanced features if elements exist
document.addEventListener('DOMContentLoaded', function() {
    enhanceSearch();
    
    // Add click handlers for donor contact buttons
    document.querySelectorAll('[data-phone]').forEach(button => {
        button.addEventListener('click', function() {
            contactDonor(this.dataset.phone);
        });
    });
    
    // Add handlers for share buttons
    document.querySelectorAll('[data-share]').forEach(button => {
        button.addEventListener('click', function() {
            const donorData = JSON.parse(this.dataset.share);
            shareDonorInfo(donorData);
        });
    });
});

// Export functions for use in other scripts
window.BloodLinkApp = {
    showNotification,
    contactDonor,
    shareDonorInfo,
    getCompatibleBloodTypes,
    validateField,
    showError,
    clearError
};