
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

// 6. Update navbar based on login status
function updateNavbar() {

    const navActions = document.querySelector(".nav-actions");

    if (!navActions) return;

    const savedUser = localStorage.getItem("streetSyncUser");

    if (savedUser) {

        try {

            const user = JSON.parse(savedUser);

            if (!user || !user.full_name) {
                throw new Error("Invalid user information");
            }

            navActions.innerHTML = `
                <span class="welcome-user">
                    Welcome, ${escapeHTML(user.full_name)}
                </span>

                <button type="button" class="btn-login" id="logoutButton">
                    Logout
                </button>

                <a href="report.html" class="btn btn-primary nav-report">
                    <i data-lucide="plus-circle"></i>
                    Report an Issue
                </a>
            `;

            document.getElementById("logoutButton")
                .addEventListener("click", function () {

                    localStorage.removeItem("streetSyncUser");

                    window.location.href = "index.html";

                });

        } catch (error) {

            localStorage.removeItem("streetSyncUser");

        }

    }

    initializeIcons();
}

// Safely display the user's name
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, function (character) {
        return {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        }[character];
    });
}

// 7. Run navbar update
updateNavbar();

// 8. Initialize all page icons
initializeIcons();

// 9. Confirmation in browser console
console.log("StreetSync JavaScript loaded successfully!");
