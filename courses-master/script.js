/* ================================================
   AV TRAINING MASTER LIBRARY - JAVASCRIPT
   Navigation and interactivity
   ================================================ */

// Course server ports (update if different)
const COURSE_PORTS = {
    audio: 9003,
    video: 9004,
    led: 9005
};

// Track expanded/collapsed state
const categoryStates = {
    audio: true,
    video: true,
    led: true,
    integrated: false
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeNavigation();
    checkServerStatus();
    loadProgress();
    setupKeyboardNavigation();
});

// Toggle course category sections
function toggleCategory(category) {
    const element = document.getElementById(`nav-${category}`);
    const toggleIcon = document.getElementById(`toggle-${category}`);
    const parent = element.closest('.course-category');
    
    if (element && toggleIcon && parent) {
        // Toggle collapsed state
        parent.classList.toggle('collapsed');
        categoryStates[category] = !parent.classList.contains('collapsed');
        
        // Save state
        localStorage.setItem(`categoryState_${category}`, categoryStates[category]);
        
        // Animate icon
        if (parent.classList.contains('collapsed')) {
            toggleIcon.style.transform = 'rotate(-90deg)';
        } else {
            toggleIcon.style.transform = 'rotate(0deg)';
        }
    }
}

// Initialize navigation
function initializeNavigation() {
    // Load saved category states
    Object.keys(categoryStates).forEach(category => {
        const savedState = localStorage.getItem(`categoryState_${category}`);
        if (savedState !== null) {
            categoryStates[category] = savedState === 'true';
            const parent = document.getElementById(`nav-${category}`)?.closest('.course-category');
            const toggleIcon = document.getElementById(`toggle-${category}`);
            
            if (parent && toggleIcon) {
                if (!categoryStates[category]) {
                    parent.classList.add('collapsed');
                    toggleIcon.style.transform = 'rotate(-90deg)';
                }
            }
        }
    });
    
    // Set up navigation link clicks
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            // If it's an external course link, don't prevent default
            if (this.getAttribute('href').includes('course/')) {
                return;
            }
            
            // For internal links, handle section switching
            const href = this.getAttribute('href');
            if (href && href.startsWith('#')) {
                e.preventDefault();
                showSection(href.substring(1));
                
                // Update active state
                document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
                this.classList.add('active');
            }
        });
    });
    
    // Set up category header clicks
    document.querySelectorAll('.category-header').forEach(header => {
        header.addEventListener('click', function() {
            const category = this.parentElement.querySelector('.nav-list')?.id.replace('nav-', '');
            if (category) {
                toggleCategory(category);
            }
        });
    });
}

// Show specific section
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.content > section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.classList.add('active');
        
        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

// Check server status
async function checkServerStatus() {
    const statusDot = document.getElementById('serverStatus');
    const serverInfo = document.getElementById('serverInfo');
    
    if (statusDot && serverInfo) {
        // Check each course server
        const results = await Promise.allSettled([
            checkPort(COURSE_PORTS.audio),
            checkPort(COURSE_PORTS.video),
            checkPort(COURSE_PORTS.led)
        ]);
        
        const onlineCount = results.filter(r => r.value === true).length;
        
        if (onlineCount === 3) {
            statusDot.className = 'status-dot online';
            serverInfo.textContent = 'All 3 courses online';
        } else if (onlineCount > 0) {
            statusDot.className = 'status-dot';
            statusDot.style.background = '#f39c12';
            serverInfo.textContent = `${onlineCount}/3 courses online`;
        } else {
            statusDot.className = 'status-dot';
            statusDot.style.background = '#e74c3c';
            serverInfo.textContent = 'Courses offline';
        }
    }
}

// Check if a port is responding
async function checkPort(port) {
    try {
        const response = await fetch(`http://localhost:${port}/`, {
            method: 'HEAD',
            cache: 'no-cache'
        });
        return response.ok;
    } catch (error) {
        return false;
    }
}

// Load progress from localStorage
function loadProgress() {
    const progress = localStorage.getItem('masterCourseProgress') || 0;
    updateProgressBar(parseInt(progress));
}

// Update progress bar
function updateProgressBar(percent) {
    const progressBar = document.getElementById('masterProgress');
    const progressText = document.getElementById('progressText');
    
    if (progressBar) {
        progressBar.style.width = `${percent}%`;
    }
    
    if (progressText) {
        progressText.textContent = `${percent}% Complete`;
    }
}

// Mark a section as complete
function markSectionComplete(sectionId) {
    // Get current progress
    const completed = JSON.parse(localStorage.getItem('completedSections') || '[]');
    
    // Add if not already completed
    if (!completed.includes(sectionId)) {
        completed.push(sectionId);
        localStorage.setItem('completedSections', JSON.stringify(completed));
        
        // Calculate new percentage (assuming 32 total sections)
        const percent = Math.round((completed.length / 32) * 100);
        updateProgressBar(percent);
        localStorage.setItem('masterCourseProgress', percent);
    }
}

// Setup keyboard navigation
function setupKeyboardNavigation() {
    document.addEventListener('keydown', function(e) {
        // Don't interfere with form inputs
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
            return;
        }
        
        const currentSection = document.querySelector('.content > section.active');
        if (!currentSection) return;
        
        const sections = Array.from(document.querySelectorAll('.content > section'));
        const currentIndex = sections.indexOf(currentSection);
        
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
            e.preventDefault();
            if (currentIndex < sections.length - 1) {
                showSection(sections[currentIndex + 1].id);
            }
        } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
            e.preventDefault();
            if (currentIndex > 0) {
                showSection(sections[currentIndex - 1].id);
            }
        }
    });
}

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Auto-check server status every 30 seconds
setInterval(checkServerStatus, 30000);

// Add smooth animations on scroll
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Observe elements for animation
document.querySelectorAll('.concept-card, .course-card, .path-card, .career-card').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(el);
});

// Utility: Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

// Utility: Format number with commas
function formatNumber(num) {
    return new Intl.NumberFormat('en-US').format(num);
}

// Export for use in inline scripts
window.AVMasterUtils = {
    markSectionComplete,
    showSection,
    updateProgressBar,
    formatCurrency,
    formatNumber
};
