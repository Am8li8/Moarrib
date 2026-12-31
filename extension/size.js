// size.js — معرب (Moarrib) — Malek ElMasry (Am8li8)
// يحمّل أبعاد النافذة بالمقاس المحفوظ (قبل الرسم فلا يحدث وميض)، ويتيح تغيير المقاس بـ Ctrl +/-.
(() => {
  "use strict";
  const SIZES = [50, 55, 60, 70, 80];
  const DEFAULT = 60;
  const KEY = "moarrib-size";

  let size = DEFAULT;
  try {
    const saved = parseInt(localStorage.getItem(KEY), 10);
    if (SIZES.includes(saved)) size = saved;
  } catch (_) { /* التخزين غير متاح: نستخدم الافتراضي */ }

  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = `sizes/s${size}.css`;
  document.head.appendChild(link);

  function apply(next) {
    if (next === size) return;
    size = next;
    link.href = `sizes/s${size}.css`;
    try { localStorage.setItem(KEY, String(size)); } catch (_) {}
  }

  window.MoarribSize = {
    bigger: () => apply(SIZES[Math.min(SIZES.length - 1, SIZES.indexOf(size) + 1)]),
    smaller: () => apply(SIZES[Math.max(0, SIZES.indexOf(size) - 1)]),
    reset: () => { apply(DEFAULT); },
    get current() { return size; },
  };
})();
