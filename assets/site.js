/* FocusLagoon website: small touches of life. No tracking, no cookies, no network requests. */
(function () {
  "use strict";
  window.__lagoon = true;
  var doc = document;
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var each = function (sel, fn, root) { Array.prototype.forEach.call((root || doc).querySelectorAll(sel), fn); };

  /* Contact address: put together here so it never sits in the HTML as plain text. */
  each("a.mail", function (a) {
    var back = function (x) { return x.split("").reverse().join(""); };
    var e = back(a.dataset.u) + "@" + back(a.dataset.d);
    a.href = "mailto:" + e;
    a.textContent = e;
  });
  var mail = doc.querySelector("a.mail");
  each(".mailbtn", function (b) { if (mail) b.href = mail.href; else b.style.display = "none"; });

  /* Siblings appear one after the other. */
  each(".steps, .worlds, .promise, .bento, .avatars, .friends-stage, .perks, .plans", function (group) {
    Array.prototype.forEach.call(group.children, function (child, i) { child.style.setProperty("--i", i); });
  });

  /* Reveal on scroll. */
  var reveals = doc.querySelectorAll(".reveal");
  if (!("IntersectionObserver" in window)) {
    each(".reveal", function (el) { el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("in");
        io.unobserve(en.target);
        /* The row of worlds scrolls sideways: show all of them once the first one is in view. */
        if (en.target.classList.contains("world")) each(".world", function (w) { w.classList.add("in"); io.unobserve(w); });
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    Array.prototype.forEach.call(reveals, function (el) { io.observe(el); });
  }

  /* Header gets a soft shadow once the page has moved. */
  var head = doc.querySelector(".site-head");
  var hero = doc.querySelector(".hero");
  var ticking = false;
  function onScroll() {
    ticking = false;
    var y = window.scrollY || 0;
    if (head) head.classList.toggle("scrolled", y > 8);
    if (hero && !calm) {
      var h = hero.offsetHeight || 1;
      if (y < h) hero.style.setProperty("--sy", (y / h).toFixed(3));
    }
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  /* The focus session in the Dynamic Island keeps running. */
  each(".island .time", function (el) {
    var parts = el.textContent.split(":");
    var left = parseInt(parts[0], 10) * 60 + parseInt(parts[1], 10);
    if (isNaN(left)) return;
    setInterval(function () {
      left = left > 0 ? left - 1 : 25 * 60;
      var m = Math.floor(left / 60), s = left % 60;
      el.textContent = (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
    }, 1000);
  });

  /* Tap a friend and it hops. */
  each(".avatars img", function (img) {
    img.addEventListener("click", function () {
      img.classList.remove("boop");
      void img.offsetWidth;
      img.classList.add("boop");
    });
    img.addEventListener("animationend", function () { img.classList.remove("boop"); });
  });

  if (calm) return;

  /* Friends drift a little with the pointer. */
  var visual = doc.querySelector(".hero-visual");
  if (hero && visual && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var raf = 0, px = 0, py = 0;
    hero.addEventListener("pointermove", function (e) {
      var r = hero.getBoundingClientRect();
      px = (e.clientX - r.left) / r.width - 0.5;
      py = (e.clientY - r.top) / r.height - 0.5;
      if (!raf) raf = requestAnimationFrame(function () {
        raf = 0;
        visual.style.setProperty("--px", px.toFixed(3));
        visual.style.setProperty("--py", py.toFixed(3));
      });
    });
    hero.addEventListener("pointerleave", function () {
      visual.style.setProperty("--px", 0);
      visual.style.setProperty("--py", 0);
    });
  }

  /* Tap the water and bubbles rise. */
  each(".water", function (water) {
    water.addEventListener("pointerdown", function (e) {
      if (e.target.closest("a, button, summary, .plus-card, .phone")) return;
      var r = water.getBoundingClientRect();
      for (var i = 0; i < 6; i++) {
        var b = doc.createElement("span");
        var size = 6 + Math.random() * 14;
        b.className = "burst";
        b.style.left = (e.clientX - r.left - size / 2 + (Math.random() - 0.5) * 36) + "px";
        b.style.top = (e.clientY - r.top - size / 2 + (Math.random() - 0.5) * 20) + "px";
        b.style.width = b.style.height = size + "px";
        b.style.setProperty("--dx", ((Math.random() - 0.5) * 60).toFixed(0) + "px");
        b.style.setProperty("--dy", (-120 - Math.random() * 140).toFixed(0) + "px");
        b.style.animationDelay = (i * 45) + "ms";
        b.addEventListener("animationend", function () { this.remove(); });
        water.appendChild(b);
      }
    });
  });
})();
