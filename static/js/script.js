document.addEventListener("DOMContentLoaded", function() {
    // Page load animation
    document.body.style.opacity = "1";

    // Sidebar Toggle Logic
    const toggleBtn = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('main-content');

    if (toggleBtn) {
        toggleBtn.addEventListener('click', function() {
            sidebar.classList.toggle('sidebar-collapsed');
            
            // On larger screens, adjust the margin. On mobile, let it overlay.
            if (window.innerWidth > 768) {
                mainContent.classList.toggle('main-expanded');
            }
        });
    }
});