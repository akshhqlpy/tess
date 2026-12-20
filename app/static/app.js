
// ========================================
// TICKET.AI - MAIN JAVASCRIPT
// ========================================

// DARK MODE
function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);

    const icon = document.getElementById("themeIcon");
    if (icon) {
        icon.textContent = theme === "dark" ? "☀" : "☾";
    }
}

function toggleTheme() {
    const current = document.documentElement.getAttribute("data-theme");
    const next = current === "dark" ? "light" : "dark";

    localStorage.setItem("ticketTheme", next);
    applyTheme(next);
}

// PASSWORD VISIBILITY
function togglePassword() {
    const password = document.getElementById("password");
    const button = document.querySelector(".show-password");

    if (!password || !button) return;

    if (password.type === "password") {
        password.type = "text";
        button.textContent = "Hide";
    } else {
        password.type = "password";
        button.textContent = "Show";
    }
}

// QUEUE FILTERING
function filterQueue() {
    const search = document.getElementById("queueSearch");
    const priority = document.getElementById("priorityFilter");
    const department = document.getElementById("departmentFilter");

    if (!search || !priority || !department) return;

    const searchValue = search.value.toLowerCase().trim();
    const priorityValue = priority.value;
    const departmentValue = department.value;

    let visibleCount = 0;

    document.querySelectorAll(".kanban-card").forEach(card => {
        const text = card.textContent.toLowerCase();
        const cardPriority = card.dataset.priority;
        const cardDepartment = card.dataset.department;

        const matchesSearch = text.includes(searchValue);
        const matchesPriority =
            priorityValue === "all" || cardPriority === priorityValue;
        const matchesDepartment =
            departmentValue === "all" ||
            cardDepartment === departmentValue;

        const visible =
            matchesSearch && matchesPriority && matchesDepartment;

        card.hidden = !visible;

        if (visible) visibleCount++;
    });

    document.querySelectorAll(".kanban-column").forEach(column => {
        const visibleCards = column.querySelectorAll(
            ".kanban-card:not([hidden])"
        );

        const count = column.querySelector(".column-count");
        if (count) count.textContent = visibleCards.length;
    });

    const noResults = document.getElementById("noQueueResults");
    if (noResults) {
        noResults.hidden = visibleCount !== 0;
    }
}

// INITIALISE PAGE
document.addEventListener("DOMContentLoaded", function () {
    const savedTheme = localStorage.getItem("ticketTheme") || "light";
    applyTheme(savedTheme);

    const themeButton = document.getElementById("themeToggle");
    if (themeButton) {
        themeButton.addEventListener("click", toggleTheme);
    }

    const search = document.getElementById("queueSearch");
    const priority = document.getElementById("priorityFilter");
    const department = document.getElementById("departmentFilter");

    if (search) search.addEventListener("input", filterQueue);
    if (priority) priority.addEventListener("change", filterQueue);
    if (department) department.addEventListener("change", filterQueue);
});
