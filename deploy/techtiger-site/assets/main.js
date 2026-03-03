(function () {
  document.documentElement.classList.add('js');

  var navToggle = document.querySelector('[data-nav-toggle]');
  var navLinks = document.querySelector('[data-nav-links]');

  if (navToggle && navLinks) {
    navToggle.addEventListener('click', function () {
      navLinks.classList.toggle('open');
      navToggle.setAttribute('aria-expanded', navLinks.classList.contains('open') ? 'true' : 'false');
    });

    navLinks.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        navLinks.classList.remove('open');
        navToggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  var yearEl = document.querySelector('[data-year]');
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  var form = document.querySelector('[data-lead-form]');
  var status = document.querySelector('[data-form-status]');

  if (form && status) {
    form.addEventListener('submit', async function (event) {
      event.preventDefault();
      status.textContent = 'Submitting...';

      var payload = {
        company: form.company.value.trim(),
        contactName: form.contactName.value.trim(),
        email: form.email.value.trim(),
        phone: form.phone.value.trim(),
        monthlyVolume: form.monthlyVolume.value,
        channels: form.channels.value.trim(),
        message: form.message.value.trim(),
        sourcePage: window.location.pathname,
      };

      try {
        var response = await fetch('/api/lead', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });

        if (!response.ok) {
          var err = await response.json().catch(function () {
            return { error: 'Failed to submit.' };
          });
          throw new Error(err.error || 'Failed to submit.');
        }

        status.textContent = 'Thank you. Your inquiry has been received.';
        form.reset();
      } catch (error) {
        status.textContent = error.message || 'Submission failed. Please try again.';
      }
    });
  }

  var revealEls = document.querySelectorAll('[data-reveal]');
  if (revealEls.length) {
    if ('IntersectionObserver' in window) {
      var obs = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible');
              obs.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.16 }
      );

      revealEls.forEach(function (el) {
        obs.observe(el);
      });
    } else {
      revealEls.forEach(function (el) {
        el.classList.add('is-visible');
      });
    }
  }
})();
