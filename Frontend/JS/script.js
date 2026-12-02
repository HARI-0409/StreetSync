
/* =========================================
   STREETSYNC - MAIN JAVASCRIPT
   Connecting People. Improving Roads.
========================================= */

// 1. Initialize Lucide icons
function initializeIcons() {
    if (window.lucide) {
        window.lucide.createIcons();
    }
}

// 2. Mobile navigation menu
const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {

    menuToggle.addEventListener("click", () => {

        navLinks.classList.toggle("active");

        const isOpen = navLinks.classList.contains("active");

        menuToggle.setAttribute("aria-expanded", String(isOpen));

        menuToggle.innerHTML = isOpen
            ? '<i data-lucide="x"></i>'
            : '<i data-lucide="menu"></i>';

        initializeIcons();
    });

    // Close menu after clicking a navigation link
    navLinks.querySelectorAll("a").forEach(link => {

        link.addEventListener("click", () => {

            navLinks.classList.remove("active");

            menuToggle.setAttribute("aria-expanded", "false");

            menuToggle.innerHTML = '<i data-lucide="menu"></i>';

            initializeIcons();
        });

    });
}

// 3. Automatically update footer year
const currentYear = document.getElementById("currentYear");

if (currentYear) {
    currentYear.textContent = new Date().getFullYear();
}

// 4. Smooth scrolling for internal section links
document.querySelectorAll('a[href^="#"]').forEach(link => {

    link.addEventListener("click", function (event) {

        const targetId = this.getAttribute("href");

        if (targetId === "#") return;

        const target = document.querySelector(targetId);

        if (target) {

            event.preventDefault();

            target.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        }

    });

});

// 5. Close mobile menu when resizing to desktop
window.addEventListener("resize", () => {

    if (window.innerWidth > 768 && navLinks && menuToggle) {

        navLinks.classList.remove("active");

        menuToggle.setAttribute("aria-expanded", "false");

        menuToggle.innerHTML = '<i data-lucide="menu"></i>';

        initializeIcons();
    }

});

// 6. Initialize all page icons
initializeIcons();

// 7. Confirmation in browser console
console.log("StreetSync JavaScript loaded successfully!");
