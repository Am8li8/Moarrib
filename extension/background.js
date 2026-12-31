// background.js — معرب (Moarrib) — Malek ElMasry (Am8li8)
// قائمة كليك يمين: حدّد نصاً ← «معرب: صحّح ...» ← يكتشف اللغة ويصحّح تلقائياً.
importScripts("fix_selection.js");

const MENU_ID = "moarrib-fix-selection";

function createMenu() {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: MENU_ID,
      title: "معرب: صحّح «%s» تلقائياً",   // %s = النص المحدد (يعرضه Chrome مختصراً)، وأيقونة الإضافة تظهر بجانبه
      contexts: ["selection"],
    });
  });
}

chrome.runtime.onInstalled.addListener(createMenu);
chrome.runtime.onStartup.addListener(createMenu);

function flashBadge(tabId, text, color) {
  chrome.action.setBadgeBackgroundColor({ color, tabId });
  chrome.action.setBadgeText({ text, tabId });
  setTimeout(() => chrome.action.setBadgeText({ text: "", tabId }), 3000);
}

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== MENU_ID || !tab || tab.id === undefined) return;
  const target = { tabId: tab.id, frameIds: [info.frameId || 0] };
  try {
    await chrome.scripting.executeScript({ target, files: ["layout.js"] });
    await chrome.scripting.executeScript({
      target,
      func: moarribFixSelection,
      args: [info.selectionText || ""],
    });
  } catch (err) {
    // صفحات لا تسمح بالحقن (chrome://، المتجر، عارض PDF...)
    flashBadge(tab.id, "!", "#c0392b");
    console.warn("[Moarrib] تعذّر تصحيح النص في هذه الصفحة:", err);
  }
});
