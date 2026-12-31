# app.py — معرب: اكتب صح، حتى لو كتبت غلط.
import re
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import (
    QFont, QFontDatabase, QGuiApplication, QIcon, QKeySequence, QShortcut, QTextOption,
)
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QPlainTextEdit,
    QPushButton, QToolButton, QVBoxLayout, QWidget,
)



def resource_path(rel: str) -> Path:
    """مسار مورد يعمل في التطوير وداخل نسخة PyInstaller."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / rel


ASSETS = resource_path("assets/ui")  # أيقونات وشعارات الواجهة (SVG)
APP_ICON = resource_path("assets/app.ico")
FONT_FILE = resource_path("fonts/IBMPlexSansArabic-Medium.ttf")

# ---------------- جدول تخطيط لوحة المفاتيح (القائمة المحفوظة) ----------------
# قائمة تخطيط لوحة المفاتيح المحفوظة: عربي (Arabic 101) مقابل إنجليزي (US QWERTY).
# كل مفتاح إنجليزي ← الحرف الذي يُكتب عند ضغطه والكيبورد على اللغة العربية.
# لإضافة تخطيط آخر (مثلاً AZERTY) أنشئ قاموساً جديداً بنفس الشكل.

EN_TO_AR = {
    # ---- بدون Shift ----
    "q": "ض", "w": "ص", "e": "ث", "r": "ق", "t": "ف", "y": "غ",
    "u": "ع", "i": "ه", "o": "خ", "p": "ح", "[": "ج", "]": "د",
    "a": "ش", "s": "س", "d": "ي", "f": "ب", "g": "ل", "h": "ا",
    "j": "ت", "k": "ن", "l": "م", ";": "ك", "'": "ط",
    "z": "ئ", "x": "ء", "c": "ؤ", "v": "ر", "b": "لا", "n": "ى",
    "m": "ة", ",": "و", ".": "ز", "/": "ظ", "`": "ذ",
    # ---- مع Shift ----
    "Q": "َ", "W": "ً", "E": "ُ", "R": "ٌ", "T": "لإ", "Y": "إ",
    "U": "‘", "I": "÷", "O": "×", "P": "؛", "{": "<", "}": ">",
    "A": "ِ", "S": "ٍ", "D": "]", "F": "[", "G": "لأ", "H": "أ",
    "J": "ـ", "K": "،", "L": "/", ":": ":", '"': '"',
    "Z": "~", "X": "ْ", "C": "}", "V": "{", "B": "لآ", "N": "آ",
    "M": "’", "<": ",", ">": ".", "?": "؟",
}

# العكس: عربي ← إنجليزي (يُبنى تلقائياً؛ الأولوية للمفاتيح بدون Shift)
AR_TO_EN = {}
for _en, _ar in EN_TO_AR.items():
    AR_TO_EN.setdefault(_ar, _en)

# ---------------- التحويل ----------------
def _compile(table):
    # الأطول أولاً حتى يُلتقط "لا" قبل "ل"
    keys = sorted(table, key=len, reverse=True)
    return re.compile("|".join(re.escape(k) for k in keys))

_RE_EN = _compile(EN_TO_AR)
_RE_AR = _compile(AR_TO_EN)


def convert(text: str, mode: str) -> str:
    """mode: 'en2ar' (إنجليزي إلى عربي) أو 'ar2en' (عربي إلى إنجليزي)"""
    if mode == "en2ar":
        return _RE_EN.sub(lambda m: EN_TO_AR[m.group()], text)
    return _RE_AR.sub(lambda m: AR_TO_EN[m.group()], text)


def detect_direction(text: str):
    """اتجاه النص حسب أول حرف ذي لغة: عربي → RTL، غيره → LTR."""
    for ch in text:
        if "\u0600" <= ch <= "\u06ff" or "\u0750" <= ch <= "\u077f" or "\ufb50" <= ch <= "\ufeff":
            return Qt.RightToLeft
        if ch.isalpha():
            return Qt.LeftToRight
    return Qt.RightToLeft  # نص فارغ أو بلا حروف


# ---------------- الألوان والأنماط (من التصميم) ----------------
BG, PANEL, GREEN, PURPLE, LABEL = "#111827", "#1f2937", "#34d399", "#a5b4fc", "#8b9cf0"
R = 30  # نصف قطر زوايا الحقول

STYLE = f"""
QWidget#root {{ background: {BG}; }}
QPlainTextEdit {{
    background: {PANEL}; color: #e5e7eb; border: none;
    padding: 46px 22px 16px 22px; font-size: 17px;
    selection-background-color: {PURPLE}; selection-color: {BG};
}}
QPlainTextEdit#input  {{ border-top-left-radius: {R}px; border-bottom-right-radius: {R}px; }}
QPlainTextEdit#output {{ border-top-right-radius: {R}px; border-bottom-left-radius: {R}px; }}
QLabel#title {{ color: {LABEL}; font-size: 14px; background: transparent; }}
QPushButton#convert {{ background: {GREEN}; border: none; border-radius: 25px; }}
QPushButton#convert:hover {{ background: #4ade80; }}
QPushButton#convert:pressed {{ background: #2bb987; }}
QPushButton#mode {{ background: {PURPLE}; border: none; border-radius: 25px; }}
QPushButton#mode:hover {{ background: #c7d2fe; }}
QPushButton#mode:pressed {{ background: #8f9ff0; }}
QToolButton {{ background: transparent; border: none; color: {GREEN}; font-size: 12px; }}
QToolButton:hover {{ color: #6ee7b7; }}
"""


def svg(name: str, width: int) -> QSvgWidget:
    """يحمّل SVG ويضبط حجمه حسب العرض مع الحفاظ على النسبة."""
    w = QSvgWidget(str(ASSETS / name))
    ratio = w.renderer().defaultSize()
    w.setFixedSize(width, round(width * ratio.height() / ratio.width()))
    w.setAttribute(Qt.WA_TransparentForMouseEvents)
    w.setStyleSheet("background: transparent;")
    return w


def button_with_svg(object_name: str, *svgs: QSvgWidget) -> QPushButton:
    btn = QPushButton()
    btn.setObjectName(object_name)
    btn.setFixedHeight(50)
    btn.setCursor(Qt.PointingHandCursor)
    lay = QHBoxLayout(btn)
    lay.setContentsMargins(0, 0, 0, 0)
    for s in svgs:
        lay.addWidget(s, 0, Qt.AlignCenter)
    return btn


class Moarrib(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self.setWindowTitle("معرب")
        self.setLayoutDirection(Qt.RightToLeft)
        self.setFixedSize(800, 600)
        self.setStyleSheet(STYLE)
        self.mode = "en2ar"

        root = QVBoxLayout(self)
        root.setContentsMargins(75, 58, 75, 72)
        root.setSpacing(0)

        # --- الترويسة: الشعار (يمين) ثم الشعار الفرعي ---
        header = QHBoxLayout()
        header.setSpacing(0)
        header.addWidget(svg("logo.svg", 128), 0, Qt.AlignVCenter)
        header.addSpacing(24)
        header.addWidget(svg("slogan.svg", 81), 0, Qt.AlignVCenter)
        header.addStretch()
        root.addLayout(header)
        root.addSpacing(49)

        # --- حقل الإدخال ---
        self.input = self._editor("input", "اكتب النص", read_only=False)
        self.input.setFixedHeight(120)
        root.addWidget(self.input)
        self.paste_btn = self._corner_icon(self.input, "paste.svg", "لصق", self.paste_text)
        root.addSpacing(19)

        # --- صف الأزرار: الاتجاه (يمين) + تحويل ---
        row = QHBoxLayout()
        row.setSpacing(18)
        self.lbl_en2ar = svg("en_to_ar.svg", 105)
        self.lbl_ar2en = svg("ar_to_en.svg", 104)
        self.lbl_ar2en.hide()
        self.mode_btn = button_with_svg("mode", self.lbl_en2ar, self.lbl_ar2en)
        self.mode_btn.setFixedWidth(180)
        self.mode_btn.clicked.connect(self.toggle_mode)
        self.convert_btn = button_with_svg("convert", svg("tahweel.svg", 96))
        self.convert_btn.clicked.connect(self.do_convert)
        row.addWidget(self.mode_btn)
        row.addWidget(self.convert_btn, 1)
        root.addLayout(row)
        root.addSpacing(19)

        # --- حقل الناتج ---
        self.output = self._editor("output", "النص المصحح", read_only=True)
        root.addWidget(self.output, 1)
        self.copy_btn = self._corner_icon(self.output, "copy.svg", "نسخ", self.copy_text)

        for key in ("Ctrl+Return", "Ctrl+Enter"):
            QShortcut(QKeySequence(key), self, activated=self.do_convert)

    # ---------- مكوّنات مساعدة ----------
    def _editor(self, name, title, read_only):
        ed = QPlainTextEdit()
        ed.setObjectName(name)
        ed.setReadOnly(read_only)
        ed.setFrameShape(QPlainTextEdit.NoFrame)
        opt = QTextOption()
        opt.setTextDirection(Qt.RightToLeft)
        opt.setAlignment(Qt.AlignRight)
        ed.document().setDefaultTextOption(opt)
        ed.textChanged.connect(lambda ed=ed: self._apply_direction(ed))
        lbl = QLabel(title, ed)  # عنوان الحقل أعلى اليمين كما في التصميم
        lbl.setObjectName("title")
        lbl.setAttribute(Qt.WA_TransparentForMouseEvents)
        lbl.move(0, 0)
        ed._title = lbl
        return ed

    def _corner_icon(self, editor, icon_file, fallback_text, slot):
        btn = QToolButton(editor)
        btn.setCursor(Qt.PointingHandCursor)
        path = ASSETS / icon_file
        if path.exists():
            btn.setIcon(QIcon(str(path)))
            btn.setIconSize(QSize(18, 18))
        else:  # حتى تُضاف الأيقونة: نص بديل
            btn.setText(fallback_text)
        btn.clicked.connect(slot)
        editor._corner = btn
        return btn

    def _apply_direction(self, ed):
        """RTL للعربي (يمين) و LTR لغيره (يسار)، ويتغير مع لغة النص."""
        direction = detect_direction(ed.toPlainText())
        opt = ed.document().defaultTextOption()
        align = Qt.AlignRight if direction == Qt.RightToLeft else Qt.AlignLeft
        if opt.textDirection() != direction or opt.alignment() != align:
            opt.setTextDirection(direction)
            opt.setAlignment(align)
            ed.document().setDefaultTextOption(opt)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        for ed in (self.input, self.output):
            t, c = ed._title, ed._corner
            t.adjustSize()
            t.move(ed.width() - t.width() - 25, 17)      # أعلى اليمين
            c.adjustSize()
            c.move(20, 17)                                # أعلى اليسار

    # ---------- السلوك ----------
    def toggle_mode(self):
        self.mode = "ar2en" if self.mode == "en2ar" else "en2ar"
        self.lbl_en2ar.setVisible(self.mode == "en2ar")
        self.lbl_ar2en.setVisible(self.mode == "ar2en")

    def do_convert(self):
        self.output.setPlainText(convert(self.input.toPlainText(), self.mode))

    def paste_text(self):
        self.input.setPlainText(QGuiApplication.clipboard().text())

    def copy_text(self):
        QGuiApplication.clipboard().setText(self.output.toPlainText())


def load_app_font() -> QFont:
    """يحمّل IBM Plex Sans Arabic من fonts/ إن وُجد، وإلا يستخدم خطوط النظام."""
    families = []
    if FONT_FILE.exists():
        font_id = QFontDatabase.addApplicationFont(str(FONT_FILE))
        if font_id != -1:
            families = QFontDatabase.applicationFontFamilies(font_id)
    font = QFont()
    font.setFamilies(families + ["IBM Plex Sans Arabic", "Noto Sans Arabic", "Segoe UI", "Tahoma"])
    font.setPointSize(11)
    return font


def main():
    if sys.platform == "win32":  # لتظهر أيقونة التطبيق في شريط المهام
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Moarrib.App")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setFont(load_app_font())
    if APP_ICON.exists():
        app.setWindowIcon(QIcon(str(APP_ICON)))
    win = Moarrib()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
