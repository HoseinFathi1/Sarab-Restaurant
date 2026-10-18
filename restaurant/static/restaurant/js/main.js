/* Sarab – main.js (simplified: nav, menu filter, details popup, cart & order) */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };

  if (window.AOS) AOS.init({ duration: 680, once: true, offset: 55 });

  /* ---------- Navbar: scrolled state, back-to-top, active link ---------- */
  window.addEventListener('scroll', function () {
    $('nav').classList.toggle('scrolled', window.scrollY > 60);
    $('btt').classList.toggle('show', window.scrollY > 300);
    document.querySelectorAll('section[id]').forEach(function (sec) {
      var top = sec.offsetTop - 110, bot = top + sec.offsetHeight;
      if (window.scrollY >= top && window.scrollY < bot) {
        document.querySelectorAll('.nav-link').forEach(function (l) { l.classList.remove('active'); });
        var lnk = document.querySelector('.nav-link[href="#' + sec.id + '"]');
        if (lnk) lnk.classList.add('active');
      }
    });
  });

  /* ---------- Smooth scroll + close mobile navbar ---------- */
  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var href = this.getAttribute('href');
      if (href === '#') return;
      var target = document.querySelector(href);
      if (!target) return;
      e.preventDefault();
      var nc = $('navmenu');
      if (nc && nc.classList.contains('show')) {
        var inst = window.bootstrap && bootstrap.Collapse.getInstance(nc);
        if (inst) inst.hide(); else nc.classList.remove('show');
      }
      setTimeout(function () {
        window.scrollTo({ top: target.offsetTop - 78, behavior: 'smooth' });
      }, 50);
    });
  });

  /* ---------- Menu filter ---------- */
  function filterMenu(cat) {
    document.querySelectorAll('.filtbtn').forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-f') === cat);
    });
    document.querySelectorAll('.mwrap').forEach(function (w) {
      var show = cat === 'all' || w.getAttribute('data-c') === cat;
      w.classList.toggle('gone', !show);
    });
  }
  document.querySelectorAll('.filtbtn').forEach(function (btn) {
    btn.addEventListener('click', function () { filterMenu(this.getAttribute('data-f')); });
  });

  /* ---------- Cart state (persisted in localStorage) ---------- */
  var STORE_KEY = 'sarab_cart_v1';
  var cart = [];

  function loadCart() {
    try {
      var raw = localStorage.getItem(STORE_KEY);
      var parsed = raw ? JSON.parse(raw) : [];
      cart = Array.isArray(parsed) ? parsed.filter(function (i) {
        return i && typeof i.title === 'string' && isFinite(i.price) && i.qty > 0;
      }) : [];
    } catch (err) { cart = []; }
  }
  function saveCart() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(cart)); } catch (err) { /* private mode etc. */ }
  }
  function money(n) { return '$' + n.toFixed(2); }
  function parsePrice(s) { return parseFloat(String(s || '').replace(/[^0-9.]/g, '')) || 0; }
  function cartCount() { return cart.reduce(function (s, i) { return s + i.qty; }, 0); }
  function cartTotal() { return cart.reduce(function (s, i) { return s + i.qty * i.price; }, 0); }

  function addToCart(item, qty) {
    var found = cart.filter(function (i) { return i.title === item.title; })[0];
    if (found) found.qty += qty;
    else cart.push({ title: item.title, price: item.price, img: item.img, qty: qty });
    saveCart();
    renderCart();
    var badge = $('cartCount');
    badge.classList.remove('bump'); void badge.offsetWidth; badge.classList.add('bump');
  }

  function itemFromCard(card) {
    return {
      title: card.getAttribute('data-title'),
      price: parsePrice(card.getAttribute('data-price')),
      img: card.getAttribute('data-img')
    };
  }

  /* ---------- Cart drawer rendering ---------- */
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function renderCart() {
    var list = $('cartList');
    list.textContent = '';
    $('cartCount').textContent = cartCount();
    $('cartCount').style.display = cartCount() ? 'flex' : 'none';

    if (!cart.length) {
      var empty = el('div', 'cdempty');
      empty.appendChild(el('i', 'fas fa-shopping-bag'));
      empty.appendChild(el('p', null, 'Your cart is empty'));
      list.appendChild(empty);
    }

    cart.forEach(function (it, idx) {
      var row = el('div', 'cditem');
      var img = el('img'); img.src = it.img; img.alt = '';
      var info = el('div', 'cdinfo');
      info.appendChild(el('div', 'cdname', it.title));
      info.appendChild(el('div', 'cdprice', money(it.price * it.qty)));
      var q = el('div', 'cdqty');
      function qbtn(act, label) {
        var btn = el('button', null, label);
        btn.type = 'button'; btn.setAttribute('data-act', act); btn.setAttribute('data-i', idx);
        return btn;
      }
      q.appendChild(qbtn('dec', '-'));
      q.appendChild(el('span', null, it.qty));
      q.appendChild(qbtn('inc', '+'));
      info.appendChild(q);
      var rm = el('button', 'cdrm'); rm.type = 'button';
      rm.setAttribute('data-act', 'rm'); rm.setAttribute('data-i', idx); rm.setAttribute('aria-label', 'Remove');
      rm.appendChild(el('i', 'fas fa-trash-alt'));
      row.appendChild(img); row.appendChild(info); row.appendChild(rm);
      list.appendChild(row);
    });

    $('cartTotal').textContent = money(cartTotal());
    $('cartFoot').style.display = cart.length ? 'block' : 'none';
  }

  $('cartList').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-act]');
    if (!b) return;
    var i = parseInt(b.getAttribute('data-i'), 10), act = b.getAttribute('data-act');
    if (!cart[i]) return;
    if (act === 'inc') cart[i].qty++;
    else if (act === 'dec') cart[i].qty = Math.max(1, cart[i].qty - 1);
    else if (act === 'rm') cart.splice(i, 1);
    saveCart(); renderCart();
  });

  $('cartClear').addEventListener('click', function () { cart = []; saveCart(); renderCart(); });

  function openCart() {
    $('orderOk').style.display = 'none';
    $('cartDrawer').classList.add('open');
    $('cartOv').classList.add('open');
    $('cartDrawer').setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }
  function closeCart() {
    $('cartDrawer').classList.remove('open');
    $('cartOv').classList.remove('open');
    $('cartDrawer').setAttribute('aria-hidden', 'true');
    if (!$('menuPop').classList.contains('open')) document.body.style.overflow = '';
  }
  $('cartBtn').addEventListener('click', openCart);
  $('cartClose').addEventListener('click', closeCart);
  $('cartOv').addEventListener('click', closeCart);

  /* ---------- Place order (front-end only: no server endpoint yet) ---------- */
  $('orderBtn').addEventListener('click', function () {
    var name = $('ordName').value.trim(), phone = $('ordPhone').value.trim();
    var err = $('ordErr');
    if (!cart.length) return;
    if (!name || phone.replace(/\D/g, '').length < 6) {
      err.textContent = 'Please enter your name and a valid phone number.';
      return;
    }
    err.textContent = '';
    var num = 'SB-' + Date.now().toString().slice(-6);
    $('orderOkMsg').textContent = 'Thanks ' + name + '! Order ' + num + ' (' + cartCount() +
      ' items, ' + money(cartTotal()) + ') is on its way to the kitchen.';
    cart = []; saveCart(); renderCart();
    $('ordName').value = ''; $('ordPhone').value = '';
    $('orderOk').style.display = 'flex';
  });
  $('orderDone').addEventListener('click', closeCart);

  /* ---------- Toast ---------- */
  var toastTimer;
  function toast(msg) {
    var t = $('toast');
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove('show'); }, 1800);
  }

  /* ---------- Menu cards: click = details, "+" = quick add ---------- */
  var menuPop = $('menuPop');
  var mpQty = 1, mpItem = null;

  function openMenuPop(card) {
    mpItem = itemFromCard(card);
    var rating = parseFloat(card.getAttribute('data-rating')) || 0;
    var old = card.getAttribute('data-old');
    var tags = card.getAttribute('data-tags') || '';

    $('mpImg').src = mpItem.img;
    $('mpImg').alt = mpItem.title;
    $('mpCat').textContent = card.getAttribute('data-cat');
    $('mpTitle').textContent = mpItem.title;
    $('mpDesc').textContent = card.getAttribute('data-desc');

    var stars = $('mpStars'); stars.textContent = '';
    var full = Math.round(rating);
    for (var s = 0; s < 5; s++) stars.appendChild(el('i', (s < full ? 'fas' : 'far') + ' fa-star'));
    var rv = el('span', null, ' ' + rating + ' (' + card.getAttribute('data-reviews') + ' reviews)');
    rv.style.cssText = 'color:#bbb;font-size:.78rem;margin-left:6px;';
    stars.appendChild(rv);

    var price = $('mpPrice'); price.textContent = card.getAttribute('data-price');
    if (old) {
      var o = el('small', null, old);
      o.style.cssText = 'color:#ccc;text-decoration:line-through;margin-left:8px;font-size:1rem;';
      price.appendChild(o);
    }

    var meta = $('mpMeta'); meta.textContent = '';
    [[card.getAttribute('data-cal') + ' kcal', 'Calories'],
     [card.getAttribute('data-time') + ' min', 'Prep Time'],
     [rating + '/5', 'Rating']].forEach(function (m) {
      var box = el('div', 'mpm');
      box.appendChild(el('div', 'mpmv', m[0]));
      box.appendChild(el('div', 'mpml', m[1]));
      meta.appendChild(box);
    });

    var tg = $('mpTags'); tg.textContent = '';
    tags.split(',').filter(Boolean).forEach(function (t) { tg.appendChild(el('span', 'mptag', t.trim())); });

    mpQty = 1;
    $('mpQnum').textContent = 1;
    resetAddBtn();
    menuPop.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
  function closeMenuPop() {
    menuPop.classList.remove('open');
    if (!$('cartDrawer').classList.contains('open')) document.body.style.overflow = '';
  }
  function resetAddBtn() {
    var b = $('mpAddCart');
    b.disabled = false;
    b.textContent = '';
    b.appendChild(el('i', 'fas fa-shopping-cart'));
    b.appendChild(document.createTextNode(' Add to Cart'));
    b.style.background = '';
  }

  document.querySelectorAll('.mcard').forEach(function (card) {
    card.addEventListener('click', function () { openMenuPop(this); });
  });
  document.querySelectorAll('.madd').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var item = itemFromCard(this.closest('.mcard'));
      addToCart(item, 1);
      toast(item.title + ' added to cart');
    });
  });
  document.querySelectorAll('.mhrt').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var ico = this.querySelector('i');
      ico.classList.toggle('far'); ico.classList.toggle('fas');
      this.style.color = ico.classList.contains('fas') ? 'var(--primary)' : '#ccc';
    });
  });

  $('mpClose').addEventListener('click', closeMenuPop);
  menuPop.addEventListener('click', function (e) { if (e.target === this) closeMenuPop(); });
  $('mpPlus').addEventListener('click', function () { $('mpQnum').textContent = ++mpQty; });
  $('mpMinus').addEventListener('click', function () { if (mpQty > 1) $('mpQnum').textContent = --mpQty; });

  $('mpAddCart').addEventListener('click', function () {
    if (!mpItem) return;
    var btn = this;
    addToCart(mpItem, mpQty);
    btn.disabled = true;
    btn.textContent = '';
    btn.appendChild(el('i', 'fas fa-check'));
    btn.appendChild(document.createTextNode(' Added to Cart!'));
    btn.style.background = 'linear-gradient(135deg,var(--green),#1a4a35)';
    setTimeout(function () { closeMenuPop(); resetAddBtn(); }, 700);
  });

  /* ---------- Reservation & contact (demo: front-end only) ---------- */
  function fakeSubmit(btnId, okId, busyHtml, idleHtml) {
    var b = $(btnId);
    if (!b) return;
    b.addEventListener('click', function () {
      var btn = this;
      btn.innerHTML = busyHtml; btn.disabled = true;
      setTimeout(function () {
        btn.innerHTML = idleHtml; btn.disabled = false;
        var ok = $(okId); ok.style.display = 'block';
        ok.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }, 1200);
    });
  }
  fakeSubmit('resBtn', 'resOk', '<i class="fas fa-spinner fa-spin"></i> Booking...', '<i class="fas fa-calendar-check"></i>Confirm Reservation');
  fakeSubmit('ctcBtn', 'ctcOk', '<i class="fas fa-spinner fa-spin"></i> Sending...', '<i class="fas fa-paper-plane"></i>Send Message');

  /* ---------- ESC closes overlays ---------- */
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { closeMenuPop(); closeCart(); }
  });

  loadCart();
  renderCart();
})();
