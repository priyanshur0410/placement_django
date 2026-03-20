// ============================================================
// Automated Campus Placement Management System
// main.js  –  Global JavaScript
// ============================================================

'use strict';

/* ── Auto-dismiss flash alerts after 4 s ─────────────────── */
(function () {
  const alerts = document.querySelectorAll('.flash-alert');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });
})();

/* ── Active nav-link highlighting ────────────────────────── */
(function () {
  const currentPath = window.location.pathname;
  document.querySelectorAll('#mainNav .nav-link').forEach(function (link) {
    const href = link.getAttribute('href');
    if (href && currentPath.startsWith(href) && href !== '/') {
      link.classList.add('active');
      link.style.color = '#fff';
    }
  });
})();

/* ── Tooltip initialization (Bootstrap 5) ────────────────── */
(function () {
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipEls.forEach(function (el) {
    new bootstrap.Tooltip(el, { trigger: 'hover' });
  });
})();

/* ── Confirm delete buttons ──────────────────────────────── */
document.querySelectorAll('[data-confirm]').forEach(function (btn) {
  btn.addEventListener('click', function (e) {
    if (!confirm(this.dataset.confirm)) {
      e.preventDefault();
    }
  });
});

/* ── Form validation feedback ────────────────────────────── */
(function () {
  const forms = document.querySelectorAll('form[novalidate]');
  forms.forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (!form.checkValidity()) {
        e.preventDefault();
        e.stopPropagation();
      }
      form.classList.add('was-validated');
    }, false);
  });
})();

/* ── Smooth scroll to top utility ────────────────────────── */
function scrollToTop() {
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

/* ── Number counter animation for KPI cards ─────────────── */
(function () {
  function animateCounter(el) {
    const target  = parseInt(el.textContent.replace(/[^0-9]/g, ''), 10);
    if (isNaN(target) || target === 0) return;
    const duration = 900;
    const step     = Math.ceil(target / (duration / 16));
    let current = 0;
    const timer = setInterval(function () {
      current += step;
      if (current >= target) {
        current = target;
        clearInterval(timer);
      }
      el.textContent = current.toLocaleString('en-IN');
    }, 16);
  }

  const observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        animateCounter(entry.target);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('.kpi-value, .stat-number').forEach(function (el) {
    observer.observe(el);
  });
})();

/* ── Package field toggle (company applications) ─────────── */
document.querySelectorAll('select[name="status"]').forEach(function (sel) {
  sel.addEventListener('change', function () {
    const form   = this.closest('form');
    const pkgCol = form ? form.querySelector('[id^="pkgCol_"]') : null;
    if (pkgCol) {
      pkgCol.style.display = (this.value === 'selected') ? '' : 'none';
    }
  });
});

/* ── Character counter for textareas ─────────────────────── */
document.querySelectorAll('textarea[maxlength]').forEach(function (ta) {
  const counter = document.createElement('div');
  counter.className = 'form-text text-end';
  ta.parentNode.appendChild(counter);
  function update() {
    const remaining = parseInt(ta.maxLength) - ta.value.length;
    counter.textContent = remaining + ' characters remaining';
    counter.style.color = remaining < 20 ? 'var(--color-danger)' : 'var(--text-muted)';
  }
  ta.addEventListener('input', update);
  update();
});

/* ── Date input: prevent past dates for deadline field ────── */
(function () {
  const deadlineInput = document.querySelector('input[name="deadline"]');
  if (deadlineInput) {
    const today = new Date().toISOString().split('T')[0];
    deadlineInput.setAttribute('min', today);
  }
})();
