// Navigation
function navigateSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    
    // Show target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.classList.add('active');
        
        // Update nav links
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
            if (link.dataset.section === sectionId) {
                link.classList.add('active');
            }
        });
        
        // Scroll to top
        window.scrollTo({top: 0, behavior: 'smooth'});
        
        // Update URL hash
        window.location.hash = sectionId;
    }
}

// Handle nav link clicks
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const sectionId = link.dataset.section;
            navigateSection(sectionId);
        });
    });
    
    // Handle initial hash
    if (window.location.hash) {
        const sectionId = window.location.hash.substring(1);
        navigateSection(sectionId);
    }
});

// Keyboard navigation
document.addEventListener('keydown', (e) => {
    const sections = [
        'intro', 
        'cat1', 'cat2', 'cat3', 'cat4', 'cat5', 'cat6', 'cat7',
        'tech', 'matrix',
        'stage1', 'stage2', 'stage3', 'stage4', 'stage5',
        'stage6', 'stage7', 'stage8', 'stage9', 'stage10'
    ];
    
    const currentSection = document.querySelector('.section.active').id;
    const currentIndex = sections.indexOf(currentSection);
    
    if (e.key === 'ArrowRight' && currentIndex < sections.length - 1) {
        navigateSection(sections[currentIndex + 1]);
    } else if (e.key === 'ArrowLeft' && currentIndex > 0) {
        navigateSection(sections[currentIndex - 1]);
    }
});
