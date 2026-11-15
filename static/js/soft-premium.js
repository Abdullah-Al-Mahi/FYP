/* SARMS Soft Premium V2 — progressive UI motion and desktop navigation.
   No backend changes; count animations always finish at values already rendered. */
(function () {
  'use strict';
  document.addEventListener('DOMContentLoaded', function () {
    const body = document.body;
    const path = window.location.pathname;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce) body.classList.add('sarms-reduced-motion');

    document.querySelectorAll('.sarm-nav-link').forEach(function (a) {
      const href = a.getAttribute('href');
      if (href && (href === path || path.startsWith(href + '/'))) {
        a.classList.add('sarms-current'); a.setAttribute('aria-current', 'page');
      }
    });

    // Count-up: only real numeric values. Text like <5s and >=0.70 remains static.
    function animateCount(el) {
      if (el.dataset.countFinished) return;
      el.dataset.countFinished = '1';
      const raw = el.dataset.sarmsCount;
      const suffix = el.dataset.sarmsSuffix || '';
      const target = Number(raw);
      if (!Number.isFinite(target)) return;
      const original = el.textContent;
      if (reduce) { el.textContent = original; return; }
      const duration = 1050;
      let start;
      function tick(now) {
        if (start === undefined) start = now;
        const progress = Math.min(1, (now - start) / duration);
        const ease = 1 - Math.pow(1 - progress, 3);
        el.textContent = String(Math.round(target * ease)) + suffix;
        if (progress < 1) requestAnimationFrame(tick);
        else el.textContent = original;
      }
      requestAnimationFrame(tick);
    }

    // Animate the actual dashboard statistics, but leave page content unchanged.
    document.querySelectorAll('.admin-kpi-number, [data-sarms-count]').forEach(function (el) {
      if (!el.dataset.sarmsCount) {
        const value = el.textContent.trim();
        if (/^\d+$/.test(value)) el.dataset.sarmsCount = value;
      }
    });

    // Number and card animations begin when visible, like the reference site.
    const elements = Array.from(document.querySelectorAll(
      '#main-content section > .row > [class*="col-"], ' +
      '#main-content section > .text-center, ' +
      '#main-content section > .p-5, ' +
      '#main-content .feature-card, #main-content .stat-card, ' +
      '#main-content .sarms-kpi-card, #main-content .page-header, ' +
      '#main-content .card:not(.modal-content), #main-content .reviewer-welcome, ' +
      '#main-content .reviewer-guidance, #main-content .reviewer-ready, ' +
      '#main-content .hero-wrap, #main-content .section-eyebrow, ' +
      '#main-content section h2, #main-content section h3'
    )).filter(function (el) { return !el.closest('.modal') && !el.closest('table'); });
    // Avoid parent+child double-opacity and animation interruption.
    const reveal = elements.filter(function (el) {
      return !elements.some(function (parent) {return parent !== el && parent.contains(el);});
    });
    const bars = Array.from(document.querySelectorAll('.sarms-progress-bar'));
    function animateBar(bar) {
      if (bar.dataset.sarmsDone) return;
      bar.dataset.sarmsDone = '1';
      const match = /^\s*([\d.]+)%\s*$/.exec(bar.style.width);
      if (!match || reduce) return;
      const target = Math.min(100, Math.max(0, Number(match[1]))) + '%';
      bar.style.width = '0%';
      bar.classList.add('sarms-score-animate');
      requestAnimationFrame(function () {
        requestAnimationFrame(function () { bar.style.width = target; });
      });
    }
    if (!reduce && 'IntersectionObserver' in window) {
      const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('sarms-visible');
          entry.target.querySelectorAll('[data-sarms-count]').forEach(animateCount);
          if (entry.target.hasAttribute('data-sarms-count')) animateCount(entry.target);
          entry.target.querySelectorAll('.sarms-progress-bar').forEach(animateBar);
          observer.unobserve(entry.target);
        });
      }, {threshold: 0.08, rootMargin: '0px 0px 25px 0px'});
      reveal.forEach(function (el, i) {
        el.classList.add('sarms-reveal');
        // Short cascade; each block receives its own observer event.
        el.style.transitionDelay = (i % 3) * 75 + 'ms';
        observer.observe(el);
      });
      // Nested numbers in any non-revealed blocks still count up on visibility.
      const numbers = Array.from(document.querySelectorAll('[data-sarms-count]'));
      const numberObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {animateCount(entry.target);numberObserver.unobserve(entry.target);}
        });
      }, {threshold: .5});
      numbers.forEach(function (el) {numberObserver.observe(el);});
      const barObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {animateBar(entry.target);barObserver.unobserve(entry.target);}
        });
      }, {threshold: .3});
      bars.forEach(function (bar) {barObserver.observe(bar);});
      // Activate after registering observers. If not supported, content remains visible.
      body.classList.add('sarms-motion-ready');
    } else {
      document.querySelectorAll('[data-sarms-count]').forEach(function (el) {el.dataset.countFinished='1';});
    }

    // Desktop workspace rail; the reviewer profile now lives in top-right navbar.
    const admin = path.startsWith('/admin/');
    const reviewer = ['/dashboard','/my-profile','/expertise','/submit'].some(function (p) {
      return path === p || path.startsWith(p + '/');
    });
    if (!admin && !reviewer) return;
    const links = admin ? [
      ['/admin/dashboard','fa-gauge-high','Dashboard'],
      ['/admin/articles','fa-file-circle-plus','Articles'],
      ['/admin/audit','fa-scroll','Audit Log']
    ] : [
      ['/dashboard','fa-gauge','Dashboard'],
      ['/submit','fa-file-arrow-up','Submit Article'],
      ['/expertise','fa-microscope','Expertise']
    ];
    const rail = document.createElement('aside');
    rail.className = 'sarms-rail';
    rail.setAttribute('aria-label', 'Workspace navigation');
    const toggle = document.createElement('button');
    toggle.type = 'button'; toggle.className = 'sarms-rail-toggle';
    toggle.innerHTML = '<i class="fa-solid fa-bars-staggered" aria-hidden="true"></i><span class="sarms-rail-label">Navigation</span>';
    toggle.setAttribute('aria-expanded','false');
    toggle.setAttribute('aria-label','Expand workspace navigation');
    toggle.addEventListener('click', function () {
      const expanded = body.classList.toggle('sarms-rail-open');
      toggle.setAttribute('aria-expanded',String(expanded));
      toggle.setAttribute('aria-label',expanded?'Collapse workspace navigation':'Expand workspace navigation');
    });
    rail.appendChild(toggle);
    links.forEach(function (item) {
      const a = document.createElement('a');
      a.className = 'sarms-rail-link'; a.href = item[0]; a.title = item[2];
      if (path === item[0] || path.startsWith(item[0] + '/')) {
        a.classList.add('is-active');a.setAttribute('aria-current','page');
      }
      const icon = document.createElement('i');
      icon.className = 'fa-solid ' + item[1];icon.setAttribute('aria-hidden','true');
      const label = document.createElement('span');label.className='sarms-rail-label';label.textContent=item[2];
      a.append(icon,label);rail.appendChild(a);
    });
    const logout = document.createElement('a');
    logout.className='sarms-rail-link sarms-rail-bottom sarms-logout';
    logout.href='/logout';logout.title='Logout';
    logout.innerHTML='<i class="fa-solid fa-right-from-bracket" aria-hidden="true"></i><span class="sarms-rail-label">Logout</span>';
    rail.appendChild(logout);body.appendChild(rail);body.classList.add('sarms-workspace');
  });
})();
