// fix_selection.js — معرب (Moarrib) — Malek ElMasry (Am8li8)
// تُحقن في الصفحة بعد النقر على «صحّح» من قائمة كليك يمين (بعد layout.js).
// ملاحظة: تُنسخ هذه الدالة كنص إلى الصفحة، لذا يجب أن تبقى مكتفية بذاتها (لا تستعمل متغيرات خارجها).
function moarribFixSelection(selectionText) {
  const M = window.Moarrib;
  if (!M) return { status: "error" };

  // ---------- إشعار صغير داخل الصفحة ----------
  function toast(message, detail) {
    try {
      const old = document.getElementById("moarrib-toast-host");
      if (old) old.remove();
      const host = document.createElement("div");
      host.id = "moarrib-toast-host";
      host.style.cssText = "all:initial;position:fixed;left:0;right:0;bottom:28px;z-index:2147483647;display:flex;justify-content:center;pointer-events:none;";
      const root = host.attachShadow({ mode: "closed" });
      const box = document.createElement("div");
      box.dir = "rtl";
      box.style.cssText = "background:#111f4a;color:#fcf1d0;border:1px solid #ffd578;border-radius:14px;padding:10px 16px;" +
        "font:600 14px/1.6 'IBM Plex Sans Arabic','Segoe UI',Tahoma,sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.35);" +
        "max-width:min(92vw,520px);text-align:right;opacity:0;transition:opacity .18s;";
      const title = document.createElement("div");
      title.textContent = message;
      box.appendChild(title);
      if (detail) {
        const sub = document.createElement("div");
        sub.textContent = detail;
        sub.style.cssText = "font-weight:400;font-size:12.5px;color:#ffd578;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;";
        box.appendChild(sub);
      }
      root.appendChild(box);
      (document.body || document.documentElement).appendChild(host);
      requestAnimationFrame(() => { box.style.opacity = "1"; });
      setTimeout(() => { box.style.opacity = "0"; setTimeout(() => host.remove(), 250); }, 2800);
    } catch (_) { /* الإشعار اختياري */ }
  }

  // ---------- العنصر النشط (مع تجاوز shadow DOM) ----------
  let el = document.activeElement;
  while (el && el.shadowRoot && el.shadowRoot.activeElement) el = el.shadowRoot.activeElement;

  const label = (mode) => (mode === "ar2en" ? "AR → EN" : "EN → AR");

  // ---------- 1) حقل نصي: input / textarea ----------
  if (el && (el.tagName === "TEXTAREA" || el.tagName === "INPUT")) {
    if (el.tagName === "INPUT" && String(el.type).toLowerCase() === "password") {
      toast("معرب لا يصحّح كلمات المرور");
      return { status: "blocked" };
    }
    let s = null, e = null;
    try { s = el.selectionStart; e = el.selectionEnd; } catch (_) {}
    if (s !== null && e !== null && e > s && !el.readOnly && !el.disabled) {
      const text = el.value.slice(s, e);
      const mode = M.detectMode(text);
      const out = M.convert(text, mode);
      el.focus();
      el.setSelectionRange(s, e);
      let ok = false;
      try { ok = document.execCommand("insertText", false, out); } catch (_) {}   // يدعم التراجع Ctrl+Z
      if (!ok) {                                                                   // بديل
        el.setRangeText(out, s, e, "select");
        el.dispatchEvent(new Event("input", { bubbles: true }));
      }
      toast("✓ تم تصحيح النص (" + label(mode) + ")", out);
      return { status: "replaced", mode };
    }
  }

  // ---------- 2) نص قابل للتحرير (contenteditable) ----------
  const sel = window.getSelection();
  const anchor = sel && sel.anchorNode && (sel.anchorNode.nodeType === 1 ? sel.anchorNode : sel.anchorNode.parentElement);
  if (sel && !sel.isCollapsed && anchor && anchor.isContentEditable) {
    const text = sel.toString();
    const mode = M.detectMode(text);
    const out = M.convert(text, mode);
    let ok = false;
    try { ok = document.execCommand("insertText", false, out); } catch (_) {}
    if (ok) {
      toast("✓ تم تصحيح النص (" + label(mode) + ")", out);
      return { status: "replaced", mode };
    }
  }

  // ---------- 3) نص غير قابل للتحرير: ننسخ الناتج للحافظة ----------
  const text = (sel && sel.toString()) || selectionText || "";
  if (!text) {
    toast("حدّد النص أولاً ثم اضغط كليك يمين");
    return { status: "empty" };
  }
  const mode = M.detectMode(text);
  const out = M.convert(text, mode);
  let copied = false;
  const saved = [];                                   // نحفظ تحديد المستخدم لنعيده بعد النسخ
  if (sel) for (let i = 0; i < sel.rangeCount; i++) saved.push(sel.getRangeAt(i));
  const prevFocus = document.activeElement;
  try {
    const ta = document.createElement("textarea");
    ta.value = out;
    ta.style.cssText = "position:fixed;top:-1000px;opacity:0;";
    (document.body || document.documentElement).appendChild(ta);
    ta.select();
    copied = document.execCommand("copy");
    ta.remove();
  } catch (_) {}
  if (sel) {
    sel.removeAllRanges();
    saved.forEach((r) => sel.addRange(r));
  }
  try { if (prevFocus && prevFocus.focus) prevFocus.focus(); } catch (_) {}
  if (!copied && navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(out).catch(() => {});
    copied = true;
  }
  toast(copied ? "✓ تم التصحيح ونُسخ للحافظة — الصقه (Ctrl+V) حيث تريد" : "تم التصحيح", out);
  return { status: copied ? "copied" : "converted", mode };
}
