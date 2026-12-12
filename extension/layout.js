// layout.js — معرب (Moarrib) — Malek ElMasry (Am8li8)
// جدول تخطيط لوحة المفاتيح المحفوظ + دوال التحويل.
// كل مفتاح إنجليزي ← الحرف الذي يُكتب عند ضغطه والكيبورد على اللغة العربية (Arabic 101).
(function (root) {
  "use strict";

  // الترتيب مهم: المفاتيح بدون Shift أولاً (لها الأولوية في التحويل العكسي).
  const PAIRS = [
    // ---- بدون Shift ----
    ["q", "ض"], ["w", "ص"], ["e", "ث"], ["r", "ق"], ["t", "ف"], ["y", "غ"],
    ["u", "ع"], ["i", "ه"], ["o", "خ"], ["p", "ح"], ["[", "ج"], ["]", "د"],
    ["a", "ش"], ["s", "س"], ["d", "ي"], ["f", "ب"], ["g", "ل"], ["h", "ا"],
    ["j", "ت"], ["k", "ن"], ["l", "م"], [";", "ك"], ["'", "ط"],
    ["z", "ئ"], ["x", "ء"], ["c", "ؤ"], ["v", "ر"], ["b", "لا"], ["n", "ى"],
    ["m", "ة"], [",", "و"], [".", "ز"], ["/", "ظ"], ["`", "ذ"],
    // ---- مع Shift ----
    ["Q", "َ"], ["W", "ً"], ["E", "ُ"], ["R", "ٌ"], ["T", "لإ"], ["Y", "إ"],
    ["U", "‘"], ["I", "÷"], ["O", "×"], ["P", "؛"], ["{", "<"], ["}", ">"],
    ["A", "ِ"], ["S", "ٍ"], ["D", "]"], ["F", "["], ["G", "لأ"], ["H", "أ"],
    ["J", "ـ"], ["K", "،"], ["L", "/"], [":", ":"], ['"', '"'],
    ["Z", "~"], ["X", "ْ"], ["C", "}"], ["V", "{"], ["B", "لآ"], ["N", "آ"],
    ["M", "’"], ["<", ","], [">", "."], ["?", "؟"],
  ];

  const EN_TO_AR = new Map(PAIRS);
  const AR_TO_EN = new Map();
  for (const [en, ar] of PAIRS) if (!AR_TO_EN.has(ar)) AR_TO_EN.set(ar, en);

  const escapeRe = (s) => s.replace(/[.*+?^${}()|[\]\\\/-]/g, "\\$&");
  // الأطول أولاً حتى يُلتقط "لا" قبل "ل"
  const compile = (map) =>
    new RegExp([...map.keys()].sort((a, b) => b.length - a.length).map(escapeRe).join("|"), "g");

  const RE_EN = compile(EN_TO_AR);
  const RE_AR = compile(AR_TO_EN);

  /** mode: "en2ar" (إنجليزي إلى عربي) أو "ar2en" (عربي إلى إنجليزي) */
  function convert(text, mode) {
    return mode === "en2ar"
      ? text.replace(RE_EN, (m) => EN_TO_AR.get(m))
      : text.replace(RE_AR, (m) => AR_TO_EN.get(m));
  }

  /** اتجاه النص حسب أول حرف ذي لغة: عربي → rtl، غيره → ltr (الفارغ → rtl). */
  function detectDirection(text) {
    for (const ch of text) {
      const c = ch.codePointAt(0);
      if ((c >= 0x0600 && c <= 0x06ff) || (c >= 0x0750 && c <= 0x077f) || (c >= 0xfb50 && c <= 0xfeff)) return "rtl";
      if (/\p{L}/u.test(ch)) return "ltr";
    }
    return "rtl";
  }

  /**
   * يكتشف اتجاه التصحيح تلقائياً من النص المحدد:
   * أحرف عربية أكثر ← "ar2en" (كُتب عربياً بالخطأ ويُراد إنجليزي)، وإلا "en2ar".
   */
  function detectMode(text) {
    let ar = 0, lat = 0;
    for (const ch of text) {
      const c = ch.codePointAt(0);
      if ((c >= 0x0600 && c <= 0x06ff) || (c >= 0x0750 && c <= 0x077f) || (c >= 0xfb50 && c <= 0xfeff)) ar++;
      else if ((c >= 0x41 && c <= 0x5a) || (c >= 0x61 && c <= 0x7a)) lat++;
    }
    return ar > lat ? "ar2en" : "en2ar";
  }

  const api = { convert, detectDirection, detectMode, EN_TO_AR, AR_TO_EN };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.Moarrib = api;
})(typeof self !== "undefined" ? self : this);
