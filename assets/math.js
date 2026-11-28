// Typesets the page's math with the self-hosted KaTeX build in assets/katex/.
// Authors write inline math as \( ... \) and display math as \[ ... \] in the HTML.
// A display equation gets its own centered box that scrolls sideways when it is wider
// than the screen, so a long formula never widens the page. Inline math that is too
// wide for its line gets the "math-wide" class and scrolls the same way.
(function () {
  'use strict';

  function markWide(root) {
    (root || document).querySelectorAll('.katex').forEach(function (k) {
      if (k.closest('.katex-display')) return;
      k.classList.remove('math-wide');
      var parent = k.parentElement;
      if (parent && k.getBoundingClientRect().width > parent.clientWidth + 1) {
        k.classList.add('math-wide');
      }
    });
  }

  function render() {
    if (!window.renderMathInElement) return;
    window.renderMathInElement(document.body, {
      delimiters: [
        { left: '\\[', right: '\\]', display: true },
        { left: '\\(', right: '\\)', display: false }
      ],
      ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code', 'option', 'svg'],
      ignoredClasses: ['no-math'],
      throwOnError: false,
      errorColor: '#e5484d',
      strict: 'ignore',
      trust: false
    });
    document.querySelectorAll('.katex-display').forEach(function (d) {
      d.setAttribute('tabindex', '0');
      d.setAttribute('role', 'group');
      d.setAttribute('aria-label', 'Equation');
    });
    document.documentElement.classList.add('math-ready');
    markWide();
    var timer;
    window.addEventListener('resize', function () {
      clearTimeout(timer);
      timer = setTimeout(markWide, 150);
    });
    document.querySelectorAll('details').forEach(function (el) {
      el.addEventListener('toggle', function () { if (el.open) markWide(el); });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', render);
  } else {
    render();
  }
})();
