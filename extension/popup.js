// popup.js — معرب (Moarrib) — Malek ElMasry (Am8li8)
(() => {
  "use strict";

  const { convert } = window.Moarrib;
  const $ = (id) => document.getElementById(id);
  const input = $("input");
  const output = $("output");
  const MODE_KEY = "moarrib-mode";

  let mode = "en2ar";
  try {
    const saved = localStorage.getItem(MODE_KEY);
    if (saved === "en2ar" || saved === "ar2en") mode = saved;
  } catch (_) { /* التخزين غير متاح: نستخدم الافتراضي */ }

  // مفتاح الاتجاه: النقر على أي نصف يختار اتجاهه (لا يحوّل تلقائياً)
  function renderMode() {
    $("sw-en2ar").hidden = mode !== "en2ar";
    $("sw-ar2en").hidden = mode !== "ar2en";
    for (const [id, m] of [["pick-en2ar", "en2ar"], ["pick-ar2en", "ar2en"]]) {
      $(id).classList.toggle("selected", mode === m);
      $(id).setAttribute("aria-pressed", String(mode === m));
    }
  }
  function setMode(m) {
    if (m === mode) return;
    mode = m;
    try { localStorage.setItem(MODE_KEY, mode); } catch (_) {}
    renderMode();
  }

  // النتيجة لا تظهر إلا بالنقر على لسان «تحويل» أو Ctrl+Enter
  function doConvert() {
    output.value = convert(input.value, mode);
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
      if (document.execCommand("paste")) flash($("paste"));
      return;
    }
    input.value = text;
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

  $("pick-en2ar").addEventListener("click", () => setMode("en2ar"));
  $("pick-ar2en").addEventListener("click", () => setMode("ar2en"));
  $("convert").addEventListener("click", doConvert);
  $("paste").addEventListener("click", pasteText);
  $("copy").addEventListener("click", copyText);
  document.addEventListener("keydown", (e) => {
    if (!(e.ctrlKey || e.metaKey)) return;
    if (e.key === "Enter") { e.preventDefault(); doConvert(); }
    else if (e.key === "+" || e.key === "=") { e.preventDefault(); window.MoarribSize.bigger(); }   // تكبير النافذة
    else if (e.key === "-") { e.preventDefault(); window.MoarribSize.smaller(); }                   // تصغيرها
    else if (e.key === "0") { e.preventDefault(); window.MoarribSize.reset(); }                     // الحجم الافتراضي
  });

  renderMode();
  input.focus();
})();
