// ============================================
// CUSTOM JAVASCRIPT - Placement Portal
// ============================================

// ---------- Page Load Animations ----------
document.addEventListener('DOMContentLoaded', function() {
    // Add fade-in animation to cards
    document.querySelectorAll('.card').forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px)';
        setTimeout(() => {
            card.style.transition = 'all 0.6s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, 100 * index);
    });
    
    // Animate stat numbers
    document.querySelectorAll('.stat-number').forEach(element => {
        const target = parseInt(element.textContent);
        if (target > 0) {
            animateNumber(element, target);
        }
    });
});

// ---------- Number Animation ----------
function animateNumber(element, target) {
    let current = 0;
    const increment = Math.ceil(target / 30);
    const duration = 800;
    const stepTime = duration / 30;
    
    const interval = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(interval);
        }
        element.textContent = current;
    }, stepTime);
}

// ---------- Timer Display ----------
function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

// ---------- Auto-dismiss Alerts ----------
setTimeout(function() {
    document.querySelectorAll('.alert:not(.alert-permanent)').forEach(function(alert) {
        const bsAlert = new bootstrap.Alert(alert);
        bsAlert.close();
    });
}, 5000);

// ---------- Confirm Delete ----------
function confirmDelete(message) {
    return confirm(message || 'Are you sure you want to delete this item?');
}

// ---------- Search Filter ----------
function filterTable(inputId, tableId) {
    const input = document.getElementById(inputId);
    const filter = input.value.toLowerCase();
    const table = document.getElementById(tableId);
    const rows = table.getElementsByTagName('tr');
    
    for (let i = 1; i < rows.length; i++) {
        const cells = rows[i].getElementsByTagName('td');
        let found = false;
        for (let j = 0; j < cells.length; j++) {
            const text = cells[j].textContent.toLowerCase();
            if (text.indexOf(filter) > -1) {
                found = true;
                break;
            }
        }
        rows[i].style.display = found ? '' : 'none';
    }
}

// ---------- Tooltip Initialization ----------
document.addEventListener('DOMContentLoaded', function() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});