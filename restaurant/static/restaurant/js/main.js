(function () {
  'use strict';

  if (window.AOS) AOS.init({ duration: 680, once: true, offset: 55 });

  var nav = document.getElementById('nav');
  var btt = document.getElementById('btt');

  function onScroll() {
    nav.classList.toggle('scrolled', window.scrollY > 60);
    btt.classList.toggle('show', window.scrollY > 300);
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  btt.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  document.querySelectorAll('.nav-link[href*="#"]').forEach(function (link) {
    link.addEventListener('click', function () {
      var menu = document.getElementById('navmenu');
      if (menu.classList.contains('show')) {
        var instance = bootstrap.Collapse.getInstance(menu);
        if (instance) instance.hide();
      }
    });
  });
})();
