/**
 * Motion — Lightweight animation system for Blueprint Studios.
 *
 * Provides framer-motion-style animations (spring, stagger, scroll-triggered)
 * for static HTML pages — no bundler, no React, no dependencies.
 *
 * Features:
 *   - Scroll-triggered entrance animations (fade-in, slide-up, scale, etc.)
 *   - Staggered list animations with spring-like timing
 *   - Hover interactions on cards, buttons, and CTA sections
 *   - Smooth anchor scrolling with offset
 *   - Parallax scrolling effects
 *
 * Usage:
 *   Add data attributes to HTML elements:
 *     <section data-animate="fade-in">
 *     <div data-animate="slide-up" data-delay="0.2" data-stagger="0.08">
 *     <a href="#section" data-smooth-scroll>
 *
 *   Built on CSS transitions and IntersectionObserver — no WASM, no canvas.
 */

(function () {
  'use strict';

  // ═══════════════════════════════════════════════════════════════════
  //  CONFIG
  // ═══════════════════════════════════════════════════════════════════

  const CONFIG = {
    threshold: 0.1,            // IntersectionObserver threshold
    rootMargin: '0px 0px -60px 0px', // Trigger slightly before element enters
    staggerBase: 80,           // ms between staggered children
    springTension: 170,        // CSS transition timing (ms) for "spring" feel
    springFriction: 26,        // — matched to ease-out cubic-bezier
  };

  // ═══════════════════════════════════════════════════════════════════
  //  ANIMATION DEFINITIONS
  // ═══════════════════════════════════════════════════════════════════

  /**
   * Each entry: { name, initial, visible, transition }
   * - initial: className(s) added before the element scrolls into view
   * - visible: className(s) swapped in when element enters
   * - transition: CSS transition property string
   */
  const ANIMATIONS = {
    'fade-in': {
      initial: 'mo-fade-initial',
      visible: 'mo-fade-visible',
    },
    'slide-up': {
      initial: 'mo-slide-up-initial',
      visible: 'mo-slide-up-visible',
    },
    'slide-down': {
      initial: 'mo-slide-down-initial',
      visible: 'mo-slide-down-visible',
    },
    'slide-left': {
      initial: 'mo-slide-left-initial',
      visible: 'mo-slide-left-visible',
    },
    'slide-right': {
      initial: 'mo-slide-right-initial',
      visible: 'mo-slide-right-visible',
    },
    'scale-in': {
      initial: 'mo-scale-initial',
      visible: 'mo-scale-visible',
    },
    'scale-up': {
      initial: 'mo-scale-up-initial',
      visible: 'mo-scale-up-visible',
    },
  };

  // ═══════════════════════════════════════════════════════════════════
  //  CSS INJECTION
  // ═══════════════════════════════════════════════════════════════════

  function injectStyles() {
    const style = document.createElement('style');
    style.textContent = `
/* ─ Motion Animation System ─────────────────────────── */

/* Shared transition */
[class^="mo-"] {
  transition: opacity 0.6s cubic-bezier(0.22, 1, 0.36, 1),
              transform 0.6s cubic-bezier(0.22, 1, 0.36, 1);
  will-change: opacity, transform;
}

/* Delay support */
[data-delay] { transition-delay: attr(data-delay number, 0s); }

/* ─ Fade In ─ */
.mo-fade-initial { opacity: 0; }
.mo-fade-visible { opacity: 1; }

/* ─ Slide Up ─ */
.mo-slide-up-initial { opacity: 0; transform: translateY(30px); }
.mo-slide-up-visible { opacity: 1; transform: translateY(0); }

/* ─ Slide Down ─ */
.mo-slide-down-initial { opacity: 0; transform: translateY(-30px); }
.mo-slide-down-visible { opacity: 1; transform: translateY(0); }

/* ─ Slide Left ─ */
.mo-slide-left-initial { opacity: 0; transform: translateX(30px); }
.mo-slide-left-visible { opacity: 1; transform: translateX(0); }

/* ─ Slide Right ─ */
.mo-slide-right-initial { opacity: 0; transform: translateX(-30px); }
.mo-slide-right-visible { opacity: 1; transform: translateX(0); }

/* ─ Scale In ─ */
.mo-scale-initial { opacity: 0; transform: scale(0.92); }
.mo-scale-visible { opacity: 1; transform: scale(1); }

/* ─ Scale Up (more dramatic) ─ */
.mo-scale-up-initial { opacity: 0; transform: scale(0.85); }
.mo-scale-up-visible { opacity: 1; transform: scale(1); }

/* ─ Stagger support ─ */
[data-stagger] > * {
  opacity: 0;
  transform: translateY(20px);
  transition: opacity 0.5s cubic-bezier(0.22, 1, 0.36, 1),
              transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
  will-change: opacity, transform;
}
[data-stagger].mo-stagger-active > * {
  opacity: 1;
  transform: translateY(0);
}

/* ─ Hover lift ─ */
[data-hover="lift"] {
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1),
              box-shadow 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  will-change: transform;
}
[data-hover="lift"]:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(45,42,38,0.12);
}

/* ─ Hover glow (CTA buttons) ─ */
[data-hover="glow"] {
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1),
              box-shadow 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}
[data-hover="glow"]:hover {
  transform: scale(1.03);
  box-shadow: 0 6px 24px rgba(232,168,124,0.45);
}

/* ─ Parallax ─ */
[data-parallax] {
  will-change: transform;
}

/* ─ Scroll progress indicator ─ */
.mo-scroll-progress {
  position: fixed;
  top: 0;
  left: 0;
  height: 3px;
  background: linear-gradient(90deg, #4A9E8E, #E8A87C);
  z-index: 9999;
  width: 0%;
  transition: width 0.1s linear;
}

/* ─ Reduced motion ─ */
@media (prefers-reduced-motion: reduce) {
  [class^="mo-"],
  [data-stagger] > *,
  [data-hover] {
    transition: none !important;
    transform: none !important;
    opacity: 1 !important;
  }
}
`;
    document.head.appendChild(style);
  }

  // ═══════════════════════════════════════════════════════════════════
  //  INTERSECTION OBSERVER — scroll-triggered animations
  // ═══════════════════════════════════════════════════════════════════

  function setupScrollAnimations() {
    const elements = document.querySelectorAll('[data-animate]');
    if (!elements.length) return;

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;

        const el = entry.target;
        const animation = el.getAttribute('data-animate');
        const def = ANIMATIONS[animation];

        if (def) {
          // Swap classes: initial → visible
          el.classList.remove(def.initial);
          el.classList.add(def.visible);
        }

        // Handle stagger containers
        const stagger = parseFloat(el.getAttribute('data-stagger') || '0');
        if (stagger > 0) {
          const children = el.querySelectorAll(':scope > *');
          el.classList.add('mo-stagger-active');
          children.forEach((child, i) => {
            child.style.transitionDelay = `${i * stagger}s`;
          });
        }

        observer.unobserve(el); // One-shot — don't re-trigger
      });
    }, {
      threshold: CONFIG.threshold,
      rootMargin: CONFIG.rootMargin,
    });

    elements.forEach((el) => {
      const animation = el.getAttribute('data-animate');
      const def = ANIMATIONS[animation];
      if (def) {
        el.classList.add(def.initial); // Start hidden
        // Apply per-element delay
        const delay = parseFloat(el.getAttribute('data-delay') || '0');
        if (delay > 0) {
          el.style.transitionDelay = `${delay}s`;
        }
      }
      observer.observe(el);
    });
  }

  // ═══════════════════════════════════════════════════════════════════
  //  SMOOTH SCROLL
  // ═══════════════════════════════════════════════════════════════════

  function setupSmoothScroll() {
    document.querySelectorAll('[data-smooth-scroll]').forEach((link) => {
      link.addEventListener('click', (e) => {
        const href = link.getAttribute('href');
        if (!href || !href.startsWith('#')) return;

        const target = document.querySelector(href);
        if (!target) return;

        e.preventDefault();
        const offset = parseInt(link.getAttribute('data-scroll-offset') || '80', 10);
        const top = target.getBoundingClientRect().top + window.pageYOffset - offset;

        window.scrollTo({
          top,
          behavior: 'smooth',
        });
      });
    });
  }

  // ═══════════════════════════════════════════════════════════════════
  //  PARALLAX
  // ═══════════════════════════════════════════════════════════════════

  function setupParallax() {
    const elements = document.querySelectorAll('[data-parallax]');
    if (!elements.length) return;

    let ticking = false;
    function onScroll() {
      if (ticking) return;
      window.requestAnimationFrame(() => {
        elements.forEach((el) => {
          const speed = parseFloat(el.getAttribute('data-parallax') || '0.3');
          const rect = el.getBoundingClientRect();
          const center = rect.top + rect.height / 2;
          const viewportCenter = window.innerHeight / 2;
          const offset = (center - viewportCenter) * speed;
          el.style.transform = `translateY(${-offset}px)`;
        });
        ticking = false;
      });
      ticking = true;
    }

    window.addEventListener('scroll', onScroll, { passive: true });
    // Initial positioning
    onScroll();
  }

  // ═══════════════════════════════════════════════════════════════════
  //  SCROLL PROGRESS INDICATOR
  // ═══════════════════════════════════════════════════════════════════

  function setupScrollProgress() {
    const bar = document.createElement('div');
    bar.className = 'mo-scroll-progress';
    document.body.prepend(bar);

    let ticking = false;
    window.addEventListener('scroll', () => {
      if (ticking) return;
      window.requestAnimationFrame(() => {
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
        bar.style.width = `${Math.min(progress, 100)}%`;
        ticking = false;
      });
      ticking = true;
    }, { passive: true });
  }

  // ═══════════════════════════════════════════════════════════════════
  //  INIT
  // ═══════════════════════════════════════════════════════════════════

  function init() {
    injectStyles();
    setupScrollAnimations();
    setupSmoothScroll();
    setupParallax();
    setupScrollProgress();
  }

  // Run on DOMContentLoaded
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
