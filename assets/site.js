/* FocusLagoon website, every page: the two things that also have to work in old browsers.
   No tracking, no cookies, no network requests. */
(function () {
  "use strict";
  var doc = document;
  var each = function (sel, fn) { Array.prototype.forEach.call(doc.querySelectorAll(sel), fn); };

  /* Contact address: put together here so it never sits in the HTML as plain text. */
  each("a.mail", function (a) {
    var back = function (x) { return x.split("").reverse().join(""); };
    var e = back(a.dataset.u) + "@" + back(a.dataset.d);
    a.href = "mailto:" + e;
    a.textContent = e;
  });
  var mail = doc.querySelector("a.mail");
  each(".mailbtn", function (b) { if (mail) b.href = mail.href; else b.style.display = "none"; });

  /* The header is clear over the water and gets a background once the page has moved. */
  var head = doc.querySelector(".site-head");
  var ticking = false;
  function onScroll() { ticking = false; head.classList.toggle("scrolled", (window.scrollY || 0) > 8); }
  if (head) {
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    onScroll();
  }
})();
