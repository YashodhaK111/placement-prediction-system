/**
 * static/js/dashboard.js
 * Client-side dynamic interaction for the Dashboard page.
 *
 * Features:
 *  - Professional custom modal confirmation dialog before deletion.
 *  - Asynchronous AJAX delete via Fetch API (no full-page reload).
 *  - Live analytics recalculation (Total, Placed, Not Placed, Rate).
 *  - Smooth row fade-out transition on deletion.
 *  - Premium toast notifications for user feedback.
 *
 * Security:
 *  - All DOM text is set via textContent (never innerHTML) to prevent XSS.
 */

document.addEventListener("DOMContentLoaded", () => {
    const predictionsTable = document.getElementById("predictions-table");
    if (!predictionsTable) return;

    // ── Custom Confirmation Modal ────────────────────────────────────────────

    /**
     * Shows a professional confirmation modal and resolves a Promise with
     * true (confirmed) or false (cancelled) when the user makes a choice.
     *
     * @param {string} title   Modal heading text.
     * @param {string} message Modal body description text.
     * @returns {Promise<boolean>}
     */
    function showConfirmModal(title, message) {
        return new Promise((resolve) => {
            // Build backdrop
            const backdrop = document.createElement("div");
            backdrop.className = "modal-backdrop";
            backdrop.setAttribute("role", "dialog");
            backdrop.setAttribute("aria-modal", "true");
            backdrop.setAttribute("aria-labelledby", "modal-title-text");

            // Build modal box
            const box = document.createElement("div");
            box.className = "modal-box";

            const icon = document.createElement("span");
            icon.className = "modal-icon";
            icon.textContent = "🗑️";

            const titleEl = document.createElement("div");
            titleEl.className = "modal-title";
            titleEl.id = "modal-title-text";
            titleEl.textContent = title;

            const msgEl = document.createElement("div");
            msgEl.className = "modal-message";
            msgEl.textContent = message;

            const actions = document.createElement("div");
            actions.className = "modal-actions";

            const cancelBtn = document.createElement("button");
            cancelBtn.className = "modal-btn-cancel";
            cancelBtn.textContent = "Cancel";
            cancelBtn.id = "modal-cancel-btn";

            const confirmBtn = document.createElement("button");
            confirmBtn.className = "modal-btn-confirm";
            confirmBtn.textContent = "Yes, Delete";
            confirmBtn.id = "modal-confirm-btn";

            actions.appendChild(cancelBtn);
            actions.appendChild(confirmBtn);

            box.appendChild(icon);
            box.appendChild(titleEl);
            box.appendChild(msgEl);
            box.appendChild(actions);
            backdrop.appendChild(box);
            document.body.appendChild(backdrop);

            // Animate in (on next frame to allow CSS transition)
            requestAnimationFrame(() => {
                requestAnimationFrame(() => {
                    backdrop.classList.add("modal-visible");
                });
            });

            /** Closes the modal with an exit animation, then resolves the Promise. */
            function closeModal(result) {
                backdrop.classList.remove("modal-visible");
                setTimeout(() => {
                    backdrop.remove();
                    resolve(result);
                }, 280);
            }

            confirmBtn.addEventListener("click", () => closeModal(true));
            cancelBtn.addEventListener("click",  () => closeModal(false));

            // Allow clicking outside the box to cancel
            backdrop.addEventListener("click", (e) => {
                if (e.target === backdrop) closeModal(false);
            });

            // Allow pressing Escape to cancel
            document.addEventListener("keydown", function onKey(e) {
                if (e.key === "Escape") {
                    document.removeEventListener("keydown", onKey);
                    closeModal(false);
                }
            });

            // Auto-focus the cancel button for accessibility
            cancelBtn.focus();
        });
    }

    // ── Delete Handler (Event Delegation) ───────────────────────────────────

    predictionsTable.addEventListener("submit", async (event) => {
        const form = event.target;
        if (!form.action.includes("/dashboard/delete")) return;

        // Prevent default browser form submission immediately
        event.preventDefault();

        // 1. Show professional confirmation modal
        const confirmed = await showConfirmModal(
            "Delete Assessment Record?",
            "This will permanently remove this placement prediction from the history. This action cannot be undone."
        );

        if (!confirmed) return;

        // Disable the delete button to prevent double-clicks
        const deleteBtn = form.querySelector("button[type='submit']");
        if (deleteBtn) {
            deleteBtn.disabled = true;
            deleteBtn.textContent = "Deleting…";
        }

        const formData = new FormData(form);
        const row = form.closest("tr");

        // 2. Perform AJAX request
        try {
            const response = await fetch(form.action, {
                method: "POST",
                body: formData,
                headers: { "X-Requested-With": "XMLHttpRequest" }
            });

            if (!response.ok) throw new Error("Server error");

            const data = await response.json();

            if (data.success) {
                showToast(data.message || "Record deleted successfully.", "success");

                // Smoothly fade and shrink the row out
                if (row) {
                    row.style.transition = "opacity 0.35s ease, transform 0.35s ease";
                    row.style.opacity = "0";
                    row.style.transform = "scale(0.97)";

                    setTimeout(() => {
                        row.remove();
                        recalculateMetrics();
                    }, 370);
                }
            } else {
                showToast(data.message || "Unable to delete record.", "danger");
                if (deleteBtn) { deleteBtn.disabled = false; deleteBtn.textContent = "Delete"; }
            }

        } catch (err) {
            showToast("An error occurred while deleting. Please try again.", "danger");
            if (deleteBtn) { deleteBtn.disabled = false; deleteBtn.textContent = "Delete"; }
        }
    });

    // ── Analytics Recalculation ──────────────────────────────────────────────

    /**
     * Recalculates Total / Placed / Not Placed / Rate from remaining table rows
     * and updates the summary tiles. Switches to the empty state if no rows remain.
     */
    function recalculateMetrics() {
        const rows = predictionsTable.querySelectorAll("tbody tr");
        const total = rows.length;

        const valTotal    = document.getElementById("val-total");
        const valPlaced   = document.getElementById("val-placed");
        const valNotPlaced = document.getElementById("val-notplaced");
        const valRate     = document.getElementById("val-rate");

        if (total === 0) {
            const tableWrapper = document.querySelector(".table-wrapper");
            const emptyState   = document.getElementById("empty-state");

            if (tableWrapper) tableWrapper.style.display = "none";
            if (emptyState) {
                emptyState.classList.remove("empty-state-hidden");
                emptyState.style.opacity = "0";
                requestAnimationFrame(() => {
                    emptyState.style.transition = "opacity 0.4s ease";
                    emptyState.style.opacity    = "1";
                });
            }

            if (valTotal)     valTotal.textContent     = "0";
            if (valPlaced)    valPlaced.textContent    = "0";
            if (valNotPlaced) valNotPlaced.textContent = "0";
            if (valRate)      valRate.textContent      = "0%";
            return;
        }

        let placedCount = 0;
        rows.forEach(r => {
            if (r.getAttribute("data-prediction") === "Placed") placedCount++;
        });

        const notPlaced = total - placedCount;
        const rate      = ((placedCount / total) * 100).toFixed(1);

        if (valTotal)     valTotal.textContent     = total.toString();
        if (valPlaced)    valPlaced.textContent    = placedCount.toString();
        if (valNotPlaced) valNotPlaced.textContent = notPlaced.toString();
        if (valRate)      valRate.textContent      = `${rate}%`;
    }

    // ── Toast Notifications ──────────────────────────────────────────────────

    /**
     * Renders a slide-in toast notification in the top-right corner.
     * Uses textContent throughout to prevent XSS.
     *
     * @param {string} message  Notification text.
     * @param {string} category 'success' | 'danger' | 'warning' | 'info'
     */
    function showToast(message, category = "success") {
        let container = document.querySelector(".toast-container");
        if (!container) {
            container = document.createElement("div");
            container.className = "toast-container";
            Object.assign(container.style, {
                position: "fixed", top: "24px", right: "24px",
                zIndex: "9999", display: "flex",
                flexDirection: "column", gap: "10px", maxWidth: "360px"
            });
            document.body.appendChild(container);
        }

        const colorMap = {
            success: "var(--success)",
            danger:  "var(--danger)",
            warning: "var(--warning)",
            info:    "var(--primary)"
        };

        const toast = document.createElement("div");
        toast.className = `alert alert-${category}`;
        Object.assign(toast.style, {
            margin: "0",
            boxShadow: "0 16px 40px rgba(15, 23, 42, 0.14)",
            borderColor: colorMap[category] || "var(--border-color)",
            transition: "all 0.38s cubic-bezier(0.175, 0.885, 0.32, 1.275)",
            transform: "translateX(60px) scale(0.9)",
            opacity: "0"
        });

        const span = document.createElement("span");
        span.textContent = message;
        toast.appendChild(span);
        container.appendChild(toast);

        // Animate in
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                toast.style.transform = "translateX(0) scale(1)";
                toast.style.opacity   = "1";
            });
        });

        // Auto-dismiss after 4 s
        setTimeout(() => {
            toast.style.transition = "all 0.35s ease";
            toast.style.transform  = "translateY(-16px)";
            toast.style.opacity    = "0";
            setTimeout(() => {
                toast.remove();
                if (container.children.length === 0) container.remove();
            }, 360);
        }, 4000);
    }
});
