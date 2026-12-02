/* Salinto landing page interactions.
   Vanilla JS: hero carousel, mobile menu, scroll reveal.
   All motion is skipped when the user prefers reduced motion. */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var SLIDE_MS = 6500;

  /* ---------------------------------------------------------
     Hero photo carousel
     --------------------------------------------------------- */
  var slides = Array.prototype.slice.call(document.querySelectorAll('[data-hero-slide]'));
  var bars = Array.prototype.slice.call(document.querySelectorAll('[data-hero-bar]'));
  var current = 0;
  var timer = null;

  function showSlide(next) {
    if (!slides.length) return;

    current = (next + slides.length) % slides.length;

    slides.forEach(function (slide, i) {
      slide.classList.toggle('is-active', i === current);
    });

    bars.forEach(function (bar) {
      bar.classList.remove('is-active');
      bar.setAttribute('aria-current', 'false');
    });

    var activeBar = bars[current];
    if (activeBar) {
      /* Force a reflow so the progress animation restarts. */
      void activeBar.offsetWidth;
      activeBar.classList.add('is-active');
      activeBar.setAttribute('aria-current', 'true');
    }
  }

  function stopCarousel() {
    if (timer) {
      window.clearInterval(timer);
      timer = null;
    }
  }

  function startCarousel() {
    stopCarousel();
    if (reduceMotion.matches || slides.length < 2) return;
    timer = window.setInterval(function () {
      showSlide(current + 1);
    }, SLIDE_MS);
  }

  bars.forEach(function (bar, i) {
    bar.addEventListener('click', function () {
      showSlide(i);
      startCarousel();
    });
  });

  if (slides.length) {
    showSlide(0);
    startCarousel();

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) {
        stopCarousel();
      } else {
        startCarousel();
      }
    });
  }

  /* ---------------------------------------------------------
     Mobile menu
     --------------------------------------------------------- */
  var menuToggle = document.querySelector('[data-menu-toggle]');
  var mobileMenu = document.querySelector('[data-mobile-menu]');

  function closeMenu() {
    if (!menuToggle || !mobileMenu) return;
    mobileMenu.classList.add('hidden');
    menuToggle.setAttribute('aria-expanded', 'false');
    menuToggle.setAttribute('aria-label', 'Open menu');
  }

  if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', function () {
      var isOpen = !mobileMenu.classList.contains('hidden');
      if (isOpen) {
        closeMenu();
        return;
      }
      mobileMenu.classList.remove('hidden');
      menuToggle.setAttribute('aria-expanded', 'true');
      menuToggle.setAttribute('aria-label', 'Close menu');
    });

    mobileMenu.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', closeMenu);
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') closeMenu();
    });
  }

  /* ---------------------------------------------------------
     Scroll reveal (staggered via --reveal-delay)
     --------------------------------------------------------- */
  var revealItems = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));

  if ('IntersectionObserver' in window && revealItems.length) {
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        });
      },
      { rootMargin: '0px 0px -10% 0px', threshold: 0.12 }
    );

    revealItems.forEach(function (item) {
      observer.observe(item);
    });
  } else {
    revealItems.forEach(function (item) {
      item.classList.add('is-visible');
    });
  }
})();
