/**
 * static/js/script.js
 * Client-side form validation for the Placement Prediction form.
 *
 * Security notes:
 *  - All DOM text is set via textContent (not innerHTML) to prevent XSS.
 *  - No sensitive data is logged to the console.
 *  - Native alert/confirm dialogs are NOT used; inline messages are shown instead.
 */

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("predict-form");



    /* ── Helpers ── */

    /**
     * Marks an input as invalid and appends an inline error message.
     * Uses textContent (safe, not innerHTML) to prevent XSS.
     */
    const markError = (input, parent, message) => {
        input.style.borderColor = "var(--danger)";
        input.style.boxShadow   = "0 0 0 3px rgba(239, 68, 68, 0.25)";

        const errSpan = document.createElement("span");
        errSpan.className = "error-message-inline";
        errSpan.textContent = message;   // safe: textContent, not innerHTML
        parent.appendChild(errSpan);
    };

    /** Clears inline error styling from an input. */
    const clearError = (input, parent) => {
        input.style.borderColor = "";
        input.style.boxShadow   = "";
        const existing = parent.querySelector(".error-message-inline");
        if (existing) existing.remove();
    };

    /**
     * Validates a numeric input field.
     * @param {string}  id        Element ID of the input.
     * @param {number}  min       Minimum allowed value.
     * @param {number}  max       Maximum allowed value.
     * @param {string}  label     Human-readable field name for error messages.
     * @param {boolean} isInteger Whether the value must be a whole number.
     * @returns {boolean} true if valid.
     */
    const validateNumericField = (id, min, max, label, isInteger = false) => {
        const input = document.getElementById(id);
        if (!input) return true;

        const parent   = input.closest(".form-group") || input.parentElement;
        const rawValue = input.value.trim();

        // Clear previous errors before re-validating
        clearError(input, parent);

        if (rawValue === "") {
            markError(input, parent, `${label} is required.`);
            return false;
        }

        const numValue = isInteger ? parseInt(rawValue, 10) : parseFloat(rawValue);

        if (isNaN(numValue)) {
            markError(input, parent, `${label} must be a number.`);
            return false;
        }

        if (isInteger && !Number.isInteger(parseFloat(rawValue))) {
            markError(input, parent, `${label} must be a whole number (no decimals).`);
            return false;
        }

        if (numValue < min || numValue > max) {
            markError(input, parent, `${label} must be between ${min} and ${max}.`);
            return false;
        }

        return true;
    };

    /**
     * Validates a <select> field ensuring a non-empty value is selected.
     */
    const validateSelectField = (id, label) => {
        const input = document.getElementById(id);
        if (!input) return true;

        const parent = input.closest(".form-group") || input.parentElement;
        clearError(input, parent);

        if (!input.value || input.value === "") {
            markError(input, parent, `${label} is required.`);
            return false;
        }

        return true;
    };

    /* ── Form Submit Handler ── */
    if (form) {
        form.addEventListener("submit", (event) => {
        let isValid = true;

        // Validate all numeric fields
        if (!validateNumericField("CGPA",               0.0,  10.0, "CGPA"))                     isValid = false;
        if (!validateNumericField("Internships",         0,    20,   "Internships",    true))     isValid = false;
        if (!validateNumericField("Projects",            0,    20,   "Projects",       true))     isValid = false;
        if (!validateNumericField("WorkshopsCertifications", 0, 30, "Workshops / Certifications", true)) isValid = false;
        if (!validateNumericField("AptitudeTestScore",   0.0,  100.0,"Aptitude Score"))           isValid = false;
        if (!validateNumericField("CommunicationSkills", 1,    10,   "Communication Skills", true)) isValid = false;
        if (!validateNumericField("SoftSkillsRating",    1.0,  5.0,  "Soft Skills Rating"))      isValid = false;
        if (!validateNumericField("SSC_Marks",           0.0,  100.0,"SSC Marks"))                isValid = false;
        if (!validateNumericField("HSC_Marks",           0.0,  100.0,"HSC Marks"))                isValid = false;

        // Validate select fields
        if (!validateSelectField("ExtracurricularActivities", "Extracurricular Activities")) isValid = false;
        if (!validateSelectField("PlacementTraining",         "Placement Training"))         isValid = false;

        if (!isValid) {
            event.preventDefault();
            // Scroll to the first error element
            const firstError = form.querySelector(".error-message-inline");
            if (firstError) {
                firstError.scrollIntoView({ behavior: "smooth", block: "center" });
            }
        } else {
            // Disable submit button to prevent double-submission
            const submitBtn = document.getElementById("submit-btn");
            if (submitBtn) {
                submitBtn.disabled = true;

                // Build spinner element with textContent only
                const spinner = document.createElement("span");
                spinner.className = "spinner";

                submitBtn.textContent = "Processing…";
                submitBtn.appendChild(spinner);
            }
        }
        });

        /* ── Live input clearing: remove error as user corrects a field ── */
        form.querySelectorAll("input, select").forEach((el) => {
            el.addEventListener("input", () => {
                const parent = el.closest(".form-group") || el.parentElement;
                if (parent) {
                    const existing = parent.querySelector(".error-message-inline");
                    if (existing) {
                        el.style.borderColor = "";
                        el.style.boxShadow   = "";
                        existing.remove();
                    }
                }
            });
        });
    }
    
    /* ── Delete (Dashboard) Handler ── */
    const bindDeleteForms = () => {
        document.querySelectorAll('form.delete-form').forEach((df) => {
            df.addEventListener('submit', async (e) => {
                e.preventDefault();
                const recordInput = df.querySelector('input[name="record_id"]');
                const recordId = recordInput ? recordInput.value : df.dataset.recordId;
                if (!recordId) return;

                // Confirmation (simple native prompt keeps implementation small)
                if (!window.confirm('Delete this assessment? This action cannot be undone.')) return;

                const submitBtn = df.querySelector('button[type="submit"]');
                const originalText = submitBtn ? submitBtn.textContent : null;
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.textContent = 'Deleting…';
                }

                const formData = new FormData(df);
                try {
                    const resp = await fetch(df.action, {
                        method: 'POST',
                        body: formData,
                        headers: { 'X-Requested-With': 'XMLHttpRequest' }
                    });
                    const data = await resp.json().catch(() => ({}));
                    if (resp.ok && data.success) {
                        const row = df.closest('tr');
                        if (row) row.remove();
                        // show a temporary success alert
                        const flash = document.createElement('div');
                        flash.className = 'alert alert-success';
                        flash.textContent = data.message || 'Assessment deleted.';
                        const container = document.querySelector('.container');
                        if (container) container.insertBefore(flash, container.firstChild);
                        setTimeout(() => flash.remove(), 3000);
                    } else {
                        const msg = data.message || 'Unable to delete the selected record.';
                        const flash = document.createElement('div');
                        flash.className = 'alert alert-danger';
                        flash.textContent = msg;
                        const container = document.querySelector('.container');
                        if (container) container.insertBefore(flash, container.firstChild);
                        setTimeout(() => flash.remove(), 4000);
                        if (submitBtn) {
                            submitBtn.disabled = false;
                            submitBtn.textContent = originalText;
                        }
                    }
                } catch (err) {
                    const flash = document.createElement('div');
                    flash.className = 'alert alert-danger';
                    flash.textContent = 'Network or server error while deleting.';
                    const container = document.querySelector('.container');
                    if (container) container.insertBefore(flash, container.firstChild);
                    setTimeout(() => flash.remove(), 4000);
                    if (submitBtn) {
                        submitBtn.disabled = false;
                        submitBtn.textContent = originalText;
                    }
                }
            });
        });
    };



    bindDeleteForms();

    /* ── Mobile Navigation Toggle ── */
    const navToggle = document.querySelector('.nav-toggle');
    const navLinks  = document.querySelector('.nav-links');
    if (navToggle && navLinks) {
        navToggle.addEventListener('click', () => {
            const expanded = navToggle.getAttribute('aria-expanded') === 'true';
            navToggle.setAttribute('aria-expanded', String(!expanded));
            navLinks.classList.toggle('nav-open');
        });
    }

    /* ── Smooth scroll for CTA buttons ── */
    document.querySelectorAll('a[href^="#"]').forEach((link) => {
        link.addEventListener('click', (event) => {
            const targetId = link.getAttribute('href');
            if (!targetId || targetId === '#') return;
            const target = document.querySelector(targetId);
            if (target) {
                event.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });


});

