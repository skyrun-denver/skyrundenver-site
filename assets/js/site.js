/* SkyRun Denver site script. v2.0 Horizon. No dependencies. */
(function () {
  'use strict';

  // Carry campaign parameters into the form's hidden fields and remember them for later pages.
  var params = new URLSearchParams(location.search);
  var keys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid'];
  try {
    keys.forEach(function (k) {
      if (params.get(k)) sessionStorage.setItem('sr_' + k, params.get(k));
    });
    if (!sessionStorage.getItem('sr_landing_page')) sessionStorage.setItem('sr_landing_page', location.origin + location.pathname + location.search);
  } catch (e) {}
  document.querySelectorAll('form.eval').forEach(function (form) {
    keys.forEach(function (k) {
      var f = form.querySelector('input[name="' + k + '"]');
      var v = null;
      try { v = sessionStorage.getItem('sr_' + k); } catch (e) {}
      if (f && v) f.value = v;
    });
    var lp = form.querySelector('input[name="skyrun_inquiry_landing_page"]');
    var here = location.origin + location.pathname;
    if (lp) { try { lp.value = sessionStorage.getItem('sr_landing_page') || here; } catch (e) { lp.value = here; } }
    form.addEventListener('submit', function (ev) {
      if (form.dataset.sent) return;            // second pass: let the Netlify post go through
      ev.preventDefault();
      var err = form.querySelector('.form-err');
      if (!form.checkValidity()) {
        var bad = form.querySelector(':invalid');
        if (err) { err.textContent = 'Please complete the highlighted fields.'; err.hidden = false; }
        if (bad) { bad.scrollIntoView({ block: 'center' }); }
        form.reportValidity();
        return;
      }
      var trap = form.querySelector('input[name="bot-field"]');
      if (trap && trap.value) { form.dataset.sent = '1'; HTMLFormElement.prototype.submit.call(form); return; }   // bots: Netlify files it as spam
      // reCAPTCHA (Netlify-provided). Netlify injects the widget at deploy; if it is on the page, it must be checked first.
      var cap = form.querySelector('textarea[name="g-recaptcha-response"]');
      if (cap && !cap.value) {
        if (err) { err.textContent = 'Please check the box that confirms you are not a robot.'; err.hidden = false; }
        var box = form.querySelector('.captcha');
        if (box) box.scrollIntoView({ block: 'center' });
        return;
      }
      var b = form.querySelector('button[type=submit]');
      if (b) { b.disabled = true; b.textContent = 'Sending'; }
      if (err) err.hidden = true;
      // HubSpot context travels with the Netlify submission. The submission-created function sends it to HubSpot
      // only after Netlify has passed it (reCAPTCHA, honeypot, spam filter), so spam never reaches the CRM.
      var hutk = (document.cookie.match(/(?:^|; )hubspotutk=([^;]+)/) || [])[1];
      var setHidden = function (n, v) { var f = form.querySelector('input[name="' + n + '"]'); if (f && v) f.value = v; };
      setHidden('hutk', hutk);
      setHidden('page_uri', location.href);
      setHidden('page_name', document.title);
      var done = false;
      var finish = function () {
        if (done) return; done = true;
        try { window.dataLayer = window.dataLayer || []; window.dataLayer.push({ event: 'generate_lead', form: 'property_evaluation', city: form.elements.skyrun_property_city.value }); } catch (e) {}
        // The native submit leaves the page, which can cut off tag hits still in flight. Hold it until gtag
        // reports each hit sent, or 1 second at most, so the owner is never stuck. go() runs exactly once.
        var sent = false;
        var go = function () {
          if (sent) return; sent = true;
          form.dataset.sent = '1';
          HTMLFormElement.prototype.submit.call(form);   // Netlify copy and the thank you page
        };
        var waiting = 0;
        var hit = function () { waiting++; var called = false; return function () { if (called) return; called = true; if (--waiting <= 0) go(); }; };
        var release = hit();   // holds the count above 0 while the events are queued, so an early callback cannot submit first
        try {   // Ad and analytics conversions; each fires only when its tag is on the page (see tags() in build_site.py)
          var city = form.elements.skyrun_property_city.value;
          if (window.gtag) {
            window.gtag('event', 'generate_lead', { form: 'property_evaluation', city: city, transport_type: 'beacon', event_callback: hit() });
            if (window.SRD_ADS_LEAD) window.gtag('event', 'conversion', { send_to: window.SRD_ADS_LEAD, transport_type: 'beacon', event_callback: hit() });
          }
          if (window.fbq) window.fbq('track', 'Lead', { content_name: 'property_evaluation' });
        } catch (e) {}
        setTimeout(go, 1000);
        release();   // with no tag on the page this submits at once
      };
      finish();
    });
  });

  // City links and chips fill the form's city field.
  var citySel = document.getElementById('city');
  var formTitle = document.getElementById('ft');
  function setCity(name, scroll) {
    if (!citySel) return;
    var opt = Array.prototype.find.call(citySel.options, function (o) { return o.text === name || o.value === name; });
    citySel.value = opt ? opt.value : '';
    if (opt) name = opt.text;
    if (formTitle && formTitle.firstChild && formTitle.firstChild.nodeType === 3) formTitle.firstChild.nodeValue = name && name !== 'Another Denver Metro city' ? 'Tell us about your ' + name + ' property.' : 'Tell us about your property.';
    document.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-city') === name ? 'true' : 'false'); });
    document.querySelectorAll('.map .city').forEach(function (c) { c.classList.toggle('on', c.getAttribute('data-city') === name); });
    if (scroll) {
      var target = document.getElementById('evaluation');
      if (target) target.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      setTimeout(function () { var f = document.getElementById('first'); if (f) f.focus({ preventScroll: true }); }, 700);
    }
  }
  document.querySelectorAll('a[data-city]').forEach(function (a) { a.addEventListener('click', function () { setCity(a.getAttribute('data-city'), false); }); });
  document.querySelectorAll('.chip[data-city]').forEach(function (c) { c.addEventListener('click', function () { setCity(c.getAttribute('data-city'), true); }); });
  document.querySelectorAll('.map .city').forEach(function (c) {
    c.setAttribute('tabindex', '0'); c.setAttribute('role', 'button');
    c.addEventListener('click', function () { setCity(c.getAttribute('data-city'), true); });
    c.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setCity(c.getAttribute('data-city'), true); } });
  });
  if (citySel) citySel.addEventListener('change', function () { if (citySel.value) setCity(citySel.options[citySel.selectedIndex].text, false); });

  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Mobile evaluation button: away while the hero or the form is on screen.
  var m = document.querySelector('.mcta'), t = document.getElementById('evaluation'), hp = document.querySelector('.hero-photo, .g-hero');
  if (m && 'IntersectionObserver' in window) {
    var hide = { form: false, hero: false };
    var apply = function () { m.classList.toggle('away', hide.form || hide.hero); };
    if (t) new IntersectionObserver(function (e) { hide.form = e[0].isIntersecting; apply(); }, { threshold: 0.05 }).observe(t);
    if (hp) new IntersectionObserver(function (e) { hide.hero = e[0].isIntersecting; apply(); }, { threshold: 0.35 }).observe(hp);
  }

  // Header over a photo turns solid once the photo scrolls away. Mobile menu toggle.
  var head = document.querySelector('.site-head');
  if (head && head.classList.contains('over')) {
    var onScroll = function () { head.classList.toggle('solid', window.scrollY > 60); };
    onScroll(); addEventListener('scroll', onScroll, { passive: true });
  }
  var menu = document.querySelector('.menu'), nav = document.getElementById('nav');
  if (menu && nav) {
    menu.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menu.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (head) head.classList.toggle('solid', open || window.scrollY > 60);
      document.body.style.overflow = open ? 'hidden' : '';
    });
    nav.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { if (nav.classList.contains('open')) menu.click(); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { menu.click(); menu.focus(); } });
  }

  // The one load moment: the hero photo settles and the copy rises once.
  document.querySelectorAll('.hero-photo').forEach(function (h) {
    var img = h.querySelector('img');
    var go = function () { requestAnimationFrame(function () { h.classList.add('is-in'); }); };
    if (reduce || !img || img.complete) go(); else { img.addEventListener('load', go); img.addEventListener('error', go); setTimeout(go, 1200); }
  });

  // Carousels: native scroll snap. Buttons, the count, and arrow keys move it; nothing autoplays.
  document.querySelectorAll('[data-carousel]').forEach(function (car) {
    var track = car.querySelector('.slides'), slides = track.children;
    var prev = car.querySelector('.prev'), next = car.querySelector('.next'), now = car.querySelector('.count b');
    var cur = function () {
      var x = track.scrollLeft, best = 0, d = Infinity;
      for (var i = 0; i < slides.length; i++) { var dd = Math.abs(slides[i].offsetLeft - track.offsetLeft - parseFloat(getComputedStyle(track).paddingLeft || 0) - x); if (dd < d) { d = dd; best = i; } }
      return best;
    };
    var go = function (i) {
      i = Math.max(0, Math.min(slides.length - 1, i));
      var pad = parseFloat(getComputedStyle(track).paddingLeft || 0);
      track.scrollTo({ left: slides[i].offsetLeft - track.offsetLeft - pad, behavior: reduce ? 'auto' : 'smooth' });
    };
    var sync = function () {
      var i = cur(), atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
      if (atEnd) i = slides.length - 1;
      if (now) now.textContent = i + 1;
      if (prev) prev.disabled = i === 0 && track.scrollLeft < 4;
      if (next) next.disabled = atEnd;
      for (var k = 0; k < slides.length; k++) slides[k].setAttribute('aria-hidden', k === i ? 'false' : 'true');
    };
    if (prev) prev.addEventListener('click', function () { go(cur() - 1); });
    if (next) next.addEventListener('click', function () { go(cur() + 1); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(cur() + 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(cur() - 1); }
    });
    var tick = null;
    track.addEventListener('scroll', function () { if (tick) cancelAnimationFrame(tick); tick = requestAnimationFrame(sync); }, { passive: true });
    addEventListener('resize', sync);
    sync();
  });

  // Parallax on full bleed photos only. Off for reduced motion and on small screens.
  var par = Array.prototype.slice.call(document.querySelectorAll('[data-parallax]'));
  if (par.length && !reduce && matchMedia('(min-width: 701px)').matches) {
    var ticking = false;
    var paint = function () {
      var vh = innerHeight;
      par.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) return;
        var img = el.querySelector('img'); if (!img) return;
        var p = (r.top + r.height / 2 - vh / 2) / (vh + r.height);   // -0.5 .. 0.5 across the viewport
        img.style.transform = 'translate3d(0,' + (p * -14).toFixed(2) + '%,0)';
      });
      ticking = false;
    };
    addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(paint); } }, { passive: true });
    addEventListener('resize', paint);
    paint();
  }

  // Homepage month: a home runs one rental model, so the calendar, ledger, and statement switch together.
  var tabs = document.querySelectorAll('.switch [data-model]');
  if (tabs.length) {
    var setModel = function (k, focus) {
      tabs.forEach(function (b) { var on = b.getAttribute('data-model') === k; b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; });
      document.querySelectorAll('[data-panel]').forEach(function (p) { p.hidden = p.getAttribute('data-panel') !== k; });
      if (focus) { var f = focus.parentNode.querySelector('[data-model="' + k + '"]'); if (f) f.focus(); }
    };
    tabs.forEach(function (b) {
      b.addEventListener('click', function () { setModel(b.getAttribute('data-model')); });
      b.addEventListener('keydown', function (e) {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        e.preventDefault();
        var sib = Array.prototype.slice.call(b.parentNode.querySelectorAll('[data-model]')), i = sib.indexOf(b);
        var n = sib[(i + (e.key === 'ArrowRight' ? 1 : -1) + sib.length) % sib.length];
        setModel(n.getAttribute('data-model'), b);
      });
    });
    setModel('str');
  }

  // Homepage month on phones and tablets: entries fold to their titles; the first in each month starts open.
  // Built here so that without the script, and on desktop, every entry reads in full.
  var ledgers = document.querySelectorAll('#month .ledger'), small = matchMedia('(max-width: 980px)');
  if (ledgers.length) {
    var fold = function () {
      ledgers.forEach(function (l, li) {
        if (l.classList.contains('fold') === small.matches) return;
        l.classList.toggle('fold', small.matches);
        l.querySelectorAll('.row').forEach(function (row, i) {
          var h = row.querySelector('h3'), p = row.querySelector('p');
          if (!small.matches) { h.textContent = h.textContent; row.classList.remove('open'); return; }
          var b = document.createElement('button');
          b.type = 'button'; b.textContent = h.textContent;
          p.id = 'entry-' + li + '-' + i;
          b.setAttribute('aria-controls', p.id);
          var set = function (on) { row.classList.toggle('open', on); b.setAttribute('aria-expanded', on ? 'true' : 'false'); };
          b.addEventListener('click', function () { set(!row.classList.contains('open')); });
          h.textContent = ''; h.appendChild(b); set(i === 0);
        });
      });
    };
    fold();
    if (small.addEventListener) small.addEventListener('change', fold); else small.addListener(fold);
  }

  // Owner pages: the section bar follows the reader.
  var toc = document.querySelectorAll('.toc a');
  if (toc.length && 'IntersectionObserver' in window) {
    var byId = {};
    toc.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { toc.forEach(function (a) { a.classList.remove('on'); a.removeAttribute('aria-current'); }); var a = byId[en.target.id]; if (a) { a.classList.add('on'); a.setAttribute('aria-current', 'true'); var bar = a.parentNode; if (bar && bar.scrollWidth > bar.clientWidth) bar.scrollTo({ left: a.offsetLeft - 80, behavior: reduce ? 'auto' : 'smooth' }); } }
      });
    }, { rootMargin: '-25% 0px -65% 0px' });
    Object.keys(byId).forEach(function (id) { var s = document.getElementById(id); if (s) spy.observe(s); });
  }
})();
