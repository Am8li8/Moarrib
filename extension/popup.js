// popup.js — معرب v2 (Moarrib) — Malek ElMasry (Am8li8)
(() => {
  "use strict";

  const { convert, detectDirection } = window.Moarrib;
  const $ = (id) => document.getElementById(id);
  const input = $("input");
  const output = $("output");
  const MODE_KEY = "moarrib-mode";

  let mode = "en2ar";
  try {
    const saved = localStorage.getItem(MODE_KEY);
    if (saved === "en2ar" || saved === "ar2en") mode = saved;
  } catch (_) { /* التخزين غير متاح: نستخدم الافتراضي */ }

  // اتجاه النص (RTL/LTR) يتبع لغته في الحقلين
  function applyDirection(el) {
    const dir = detectDirection(el.value);
    el.dir = dir;
    el.style.textAlign = dir === "rtl" ? "right" : "left";
  }

  function renderMode() {
    $("lbl-en2ar").hidden = mode !== "en2ar";
    $("lbl-ar2en").hidden = mode !== "ar2en";
    $("mode").title = mode === "en2ar" ? "إنجليزي إلى عربي — اضغط للتبديل" : "عربي إلى إنجليزي — اضغط للتبديل";
  }

  // التبديل لا يحوّل تلقائياً
  function toggleMode() {
    mode = mode === "en2ar" ? "ar2en" : "en2ar";
    try { localStorage.setItem(MODE_KEY, mode); } catch (_) {}
    renderMode();
  }

  // النتيجة لا تظهر إلا بزر «تحويل» أو Ctrl+Enter
  function doConvert() {
    output.value = convert(input.value, mode);
    applyDirection(output);
  }

  function flash(btn) {
    btn.classList.add("done");
    setTimeout(() => btn.classList.remove("done"), 1200);
  }

  async function pasteText() {
    let text = null;
    try {
      text = await navigator.clipboard.readText();
    } catch (_) {
      input.focus();
      if (document.execCommand("paste")) { applyDirection(input); flash($("paste")); }
      return;
    }
    input.value = text;
    applyDirection(input);
    input.focus();
    flash($("paste"));
  }

  async function copyText() {
    const text = output.value;
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
    } catch (_) {
      output.select();
      document.execCommand("copy");
      output.setSelectionRange(0, 0);
    }
    flash($("copy"));
  }

  $("mode").addEventListener("click", toggleMode);
  $("convert").addEventListener("click", doConvert);
  $("paste").addEventListener("click", pasteText);
  $("copy").addEventListener("click", copyText);
  input.addEventListener("input", () => applyDirection(input));
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); doConvert(); }
  });

  renderMode();
  applyDirection(input);
  applyDirection(output);
  input.focus();
})();
