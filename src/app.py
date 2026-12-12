# app.py — معرب: اكتب صح، حتى لو كتبت غلط.  (الإصدار 2 — الواجهة الجديدة)
import os
import re
import sys
from pathlib import Path

from PySide6.QtCore import QRectF, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import (
    QColor, QDesktopServices, QFont, QFontDatabase, QIcon, QImage, QKeySequence,
    QPainter, QPainterPath, QShortcut, QTextOption,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication, QPlainTextEdit, QWidget


def resource_path(rel: str) -> Path:
    """مسار مورد يعمل في التطوير وداخل نسخة PyInstaller."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / rel


ASSETS = resource_path("assets/ui")  # شعارات ونصوص وأزرار الواجهة (SVG)
APP_ICON = resource_path("assets/app.ico")
FONT_FILE = resource_path("fonts/IBMPlexSansArabic-Medium.ttf")
INFO_URL = "https://telegra.ph/%D9%85%D8%B9%D8%B1%D8%A8-Moarrib-12-02"

# ---------------- جدول تخطيط لوحة المفاتيح (القائمة المحفوظة) ----------------
# كل مفتاح إنجليزي ← الحرف الذي يُكتب عند ضغطه والكيبورد على اللغة العربية (Arabic 101).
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
    keys = sorted(table, key=len, reverse=True)  # الأطول أولاً حتى يُلتقط "لا" قبل "ل"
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


# ---------------- التصميم (لوحة 600×800؛ العناصر مكبّرة لوضوح أفضل) ----------------
DESIGN_W, DESIGN_H = 600, 800

OUTER, CARD, PANEL, FIELD, PILL = "#010736", "#111f4a", "#152456", "#2e406e", "#2c3d6e"
LINE, CREAM, YELLOW, INK = "#868ca0", "#fcf1d0", "#ffd578", "#22396f"

M = 18                 # هامش البطاقة عن حافة النافذة
PX, PW = 50, 500       # حدود المحتوى الأفقية (يسار، عرض)
K = PW / 404           # معامل تكبير العناصر عن التصميم الأصلي (≈ 1.24)

# نسب أبعاد الصور (تُستخدم إن كان ملف SVG ناقصاً حتى لا يختل التخطيط)
DEFAULT_ASPECT = {
    "logo.svg": 1.2, "slogan.svg": 2.11, "tahweel.svg": 6.66, "write_text.svg": 8.32,
    "right_text.svg": 7.19, "paste_text.svg": 5.51, "copy_text_1.svg": 4.76, "ar_en.svg": 5.84,
    "en_ar.svg": 5.84, "all_right.svg": 17.12, "more_info.svg": 14.46, "here_text.svg": 4.3,
}


def pick_scale() -> float:
    """حجم النافذة يتكيف مع ارتفاع الشاشة (يمكن فرضه بالمتغير MOARRIB_SCALE)."""
    env = os.environ.get("MOARRIB_SCALE")
    if env:
        try:
            return float(env)
        except ValueError:
            pass
    screen = QApplication.primaryScreen()
    h = screen.availableGeometry().height() if screen else DESIGN_H
    return max(0.75, min(1.3, (h - 70) / DESIGN_H))


def corner_path(r: QRectF, tl=0.0, tr=0.0, br=0.0, bl=0.0) -> QPainterPath:
    """مستطيل بنصف قطر مختلف لكل زاوية."""
    p = QPainterPath()
    p.moveTo(r.left() + tl, r.top())
    p.lineTo(r.right() - tr, r.top())
    if tr:
        p.arcTo(r.right() - 2 * tr, r.top(), 2 * tr, 2 * tr, 90, -90)
    p.lineTo(r.right(), r.bottom() - br)
    if br:
        p.arcTo(r.right() - 2 * br, r.bottom() - 2 * br, 2 * br, 2 * br, 0, -90)
    p.lineTo(r.left() + bl, r.bottom())
    if bl:
        p.arcTo(r.left(), r.bottom() - 2 * bl, 2 * bl, 2 * bl, 270, -90)
    p.lineTo(r.left(), r.top() + tl)
    if tl:
        p.arcTo(r.left(), r.top(), 2 * tl, 2 * tl, 180, -90)
    p.closeSubpath()
    return p


def warn(msg: str):
    try:
        print(f"[Moarrib] {msg}", file=sys.stderr)
    except Exception:
        pass


# ---------------- ملفات SVG: قصّ تلقائي على حدود المحتوى ----------------
class SvgArt:
    """يحمّل SVG ويقصّه تلقائياً على حدود المحتوى الفعلي (مهما كانت لوحة التصدير)."""

    def __init__(self, name: str):
        self.name = name
        self.ok = False
        self.bounds = QRectF()
        path = ASSETS / name
        if not path.exists():
            warn(f"ملف مفقود: {path}")
            return
        self.renderer = QSvgRenderer(path.read_bytes())
        if not self.renderer.isValid():
            warn(f"ملف SVG غير صالح: {path}")
            return
        self._measure()
        self.ok = self.bounds.width() > 0
        if not self.ok:
            warn(f"تعذر قياس محتوى: {path}")

    def _measure(self):
        vb = self.renderer.viewBoxF()
        k = 1024 / max(vb.width(), vb.height())
        w, h = max(1, round(vb.width() * k)), max(1, round(vb.height() * k))
        img = QImage(w, h, QImage.Format_ARGB32)
        img.fill(0)
        p = QPainter(img)
        self.renderer.render(p, QRectF(0, 0, w, h))
        p.end()
        alpha = img.convertToFormat(QImage.Format_Alpha8)
        bpl, data = alpha.bytesPerLine(), bytes(alpha.constBits())
        cols, rows = 0, []
        for y in range(h):
            row = data[y * bpl:y * bpl + w]
            if any(row):
                rows.append(y)
                cols |= int.from_bytes(row, "little")
        if not rows:
            return
        occupied = "".join("1" if c else "0" for c in cols.to_bytes(w, "little"))
        left, right = occupied.index("1"), occupied.rindex("1")
        top, bottom = rows[0], rows[-1]
        pad = 1
        self.bounds = QRectF(vb.x() + (left - pad) / k, vb.y() + (top - pad) / k,
                             (right - left + 1 + 2 * pad) / k, (bottom - top + 1 + 2 * pad) / k)

    @property
    def aspect(self) -> float:
        if self.ok:
            return self.bounds.width() / self.bounds.height()
        return DEFAULT_ASPECT.get(self.name, 1.0)

    def draw(self, p: QPainter, rect: QRectF):
        if self.ok:
            self.renderer.setViewBox(self.bounds)
            self.renderer.render(p, rect)


class SvgButton(QWidget):
    """صورة SVG (نص/شعار/زر)، قابلة للنقر اختيارياً مع تأثير تمرير وضغط."""
    clicked = Signal()

    def __init__(self, art: SvgArt, parent, clickable=True, pad=0, fallback="", fallback_bg=None):
        super().__init__(parent)
        self.art, self.clickable, self.pad = art, clickable, pad
        self.fallback, self.fallback_bg = fallback, fallback_bg  # بديل إن كان الملف ناقصاً
        self._hover = self._pressed = False
        self.setAttribute(Qt.WA_TransparentForMouseEvents, not clickable)
        if clickable:
            self.setCursor(Qt.PointingHandCursor)

    def set_art(self, art: SvgArt):
        self.art = art
        self.update()

    def place(self, x, y, w, s):
        """يضع العنصر عند (x, y) وبعرض w بوحدات التصميم؛ الارتفاع من نسبة الصورة."""
        pw = w * s
        ph = pw / self.art.aspect
        self.setGeometry(round(x * s) - self.pad, round(y * s) - self.pad,
                         round(pw) + 2 * self.pad, round(ph) + 2 * self.pad)

    def enterEvent(self, e):
        self._hover = True
        self.update()

    def leaveEvent(self, e):
        self._hover = self._pressed = False
        self.update()

    def mousePressEvent(self, e):
        if self.clickable and e.button() == Qt.LeftButton:
            self._pressed = True
            self.update()

    def mouseReleaseEvent(self, e):
        was = self._pressed
        self._pressed = False
        self.update()
        if was and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
        if self.clickable:
            p.setOpacity(0.78 if self._pressed else (0.9 if self._hover else 1.0))
        r = QRectF(self.rect()).adjusted(self.pad, self.pad, -self.pad, -self.pad)
        if self.art.ok:
            self.art.draw(p, r)
            return
        if self.fallback_bg:
            p.fillPath(corner_path(r, bl=r.height() / 2), QColor(self.fallback_bg))
        if self.fallback:
            p.setPen(QColor(INK if self.fallback_bg else CREAM))
            f = p.font()
            f.setPixelSize(max(9, round(r.height() * 0.5)))
            p.setFont(f)
            p.drawText(r, Qt.AlignCenter, self.fallback)


class Pill(QWidget):
    """زر صغير («لصق النص» / «نسخ النص») يظهر عليه ✓ لثانية بعد النقر."""
    clicked = Signal()

    def __init__(self, art: SvgArt, label_w: float, parent, s: float, fallback="", radius=4.0):
        super().__init__(parent)
        self.art, self.label_w, self.s, self.fallback = art, label_w, s, fallback
        self.radius = radius
        self._hover = self._pressed = self._done = False
        self.setCursor(Qt.PointingHandCursor)

    def flash(self):
        self._done = True
        self.update()
        QTimer.singleShot(1200, self._reset)

    def _reset(self):
        self._done = False
        self.update()

    def enterEvent(self, e):
        self._hover = True
        self.update()

    def leaveEvent(self, e):
        self._hover = self._pressed = False
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._pressed = True
            self.update()

    def mouseReleaseEvent(self, e):
        was = self._pressed
        self._pressed = False
        self.update()
        if was and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect())
        bg = "#263662" if self._pressed else ("#364a7d" if self._hover else PILL)
        rad = self.radius * self.s
        p.fillPath(corner_path(r, rad, rad, rad, rad), QColor(bg))
        if self._done:
            p.setPen(QColor(YELLOW))
            f = p.font()
            f.setPixelSize(round(r.height() * 0.7))
            p.setFont(f)
            p.drawText(r, Qt.AlignCenter, "✓")
        elif self.art.ok:
            w = self.label_w * self.s
            h = w / self.art.aspect
            self.art.draw(p, QRectF(r.center().x() - w / 2, r.center().y() - h / 2, w, h))
        elif self.fallback:
            p.setPen(QColor(CREAM))
            f = p.font()
            f.setPixelSize(round(r.height() * 0.5))
            p.setFont(f)
            p.drawText(r, Qt.AlignCenter, self.fallback)


# ---------------- النافذة ----------------
class Moarrib(QWidget):
    def __init__(self):
        super().__init__()
        s = self.s = pick_scale()
        self.setWindowTitle("معرب")
        self.setLayoutDirection(Qt.RightToLeft)
        self.setFixedSize(round(DESIGN_W * s), round(DESIGN_H * s))
        self.mode = "en2ar"

        arts = {n: SvgArt(n) for n in DEFAULT_ASPECT}
        asp = lambda n: arts[n].aspect  # noqa: E731

        # ---- التخطيط العمودي (بوحدات التصميم) ----
        logo_w, slog_w = 47 * K, 70 * K
        logo_h, slog_h = logo_w / asp("logo.svg"), slog_w / asp("slogan.svg")
        logo_y = M + 38
        slog_y = logo_y + (logo_h - slog_h) / 2
        div_y = logo_y + logo_h + 16
        ph = 180 * K                                  # ارتفاع اللوحة
        pin_y = div_y + 34
        pout_y = pin_y + ph + 20 * K
        btn_y = pout_y + ph                           # الأزرار ملتصقة بأسفل لوحة الناتج
        mode_w, conv_w = 179 * K, 204 * K
        mode_h = mode_w / asp("en_ar.svg")
        f1_w = 194 * K
        f1_y = btn_y + mode_h + 37
        f2_y = f1_y + f1_w / asp("all_right.svg") + 16
        more_w, here_w, gap = 152 * K, 37 * K, 3
        f2_x = (DESIGN_W - (more_w + here_w + gap)) / 2

        # مستطيلات الرسم
        self.g = {
            "card": (M, M, DESIGN_W - 2 * M, DESIGN_H - 2 * M),
            "divider": (PX, div_y, PW),
            "in": (PX, pin_y, PW, ph),
            "out": (PX, pout_y, PW, ph),
        }

        def place(name, x, y, w, clickable=False, fallback="", fallback_bg=None, pad=0):
            btn = SvgButton(arts[name], self, clickable=clickable, pad=pad,
                            fallback=fallback, fallback_bg=fallback_bg)
            btn.place(x, y, w, s)
            return btn

        # الترويسة
        place("logo.svg", PX + PW - logo_w, logo_y, logo_w)
        place("slogan.svg", PX, slog_y, slog_w)

        # الحقلان وعناوينهما وأزرار لصق/نسخ
        for key, py, title, tw, fb, pill_art, pill_w, pill_fb, slot in (
            ("in", pin_y, "write_text.svg", 70 * K, "اكتب النص", "paste_text.svg", 40 * K, "لصق النص", self.paste_text),
            ("out", pout_y, "right_text.svg", 66 * K, "النص المصحح", "copy_text_1.svg", 34 * K, "نسخ النص", self.copy_text),
        ):
            th = tw / asp(title)
            tbtn = SvgButton(arts[title], self, clickable=False, fallback=fb)
            tbtn.setGeometry(round((PX + PW - 17 * K - tw) * s), round((py + 26 * K - th / 2) * s),
                             round(tw * s), round(th * s))
            pill = Pill(arts[pill_art], pill_w, self, s, pill_fb, radius=4 * K)
            pill.setGeometry(round((PX + 14 * K) * s), round((py + 16 * K) * s), round(64 * K * s), round(21 * K * s))
            pill.clicked.connect(slot)
            setattr(self, "paste_btn" if key == "in" else "copy_btn", pill)
            ed = self._editor((PX + 12 * K, py + 43 * K, 380 * K, 120 * K), read_only=(key == "out"))
            setattr(self, "input" if key == "in" else "output", ed)

        # الأزرار: الاتجاه (يسار) + تحويل (يمين) — الصورة نفسها تحمل شكل الزر ولونه
        self.art_en2ar, self.art_ar2en = arts["en_ar.svg"], arts["ar_en.svg"]
        self.mode_btn = place("en_ar.svg", PX, btn_y, mode_w, True, "EN → AR", YELLOW)
        self.mode_btn.clicked.connect(self.toggle_mode)
        self.convert_btn = place("tahweel.svg", PX + PW - conv_w, btn_y, conv_w, True, "تحويل", CREAM)
        self.convert_btn.clicked.connect(self.do_convert)

        # التذييل
        place("all_right.svg", (DESIGN_W - f1_w) / 2, f1_y, f1_w)
        place("more_info.svg", f2_x + here_w + gap, f2_y, more_w)
        self.link = place("here_text.svg", f2_x, f2_y, here_w, True, "هنا", pad=int(3 * s))
        self.link.setToolTip("معرّب Moarrib — للمزيد من المعلومات")
        self.link.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(INFO_URL)))

        for key in ("Ctrl+Return", "Ctrl+Enter"):
            QShortcut(QKeySequence(key), self, activated=self.do_convert)

    # ---------- بناء المكوّنات ----------
    def _editor(self, rect, read_only):
        s = self.s
        x, y, w, h = rect
        ed = QPlainTextEdit(self)
        ed.setReadOnly(read_only)
        ed.setFrameShape(QPlainTextEdit.NoFrame)
        ed.setGeometry(round(x * s), round(y * s), round(w * s), round(h * s))
        ks = K * s
        ed.setStyleSheet(f"""
            QPlainTextEdit {{ background: {FIELD}; border: none; border-radius: {round(6 * ks)}px; color: {CREAM};
                selection-background-color: {YELLOW}; selection-color: {INK}; }}
            QScrollBar:vertical {{ background: transparent; width: {round(9 * ks)}px; margin: {round(6 * ks)}px 2px; }}
            QScrollBar::handle:vertical {{ background: rgba(252,241,208,70); border-radius: {round(3 * ks)}px; min-height: 24px; }}
            QScrollBar::handle:vertical:hover {{ background: rgba(252,241,208,140); }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
        """)
        f = ed.font()
        f.setPixelSize(round(15 * ks))
        ed.setFont(f)
        ed.document().setDocumentMargin(10 * ks)
        opt = QTextOption()
        opt.setTextDirection(Qt.RightToLeft)
        opt.setAlignment(Qt.AlignRight)
        ed.document().setDefaultTextOption(opt)
        ed.textChanged.connect(lambda ed=ed: self._apply_direction(ed))
        return ed

    def _apply_direction(self, ed):
        """RTL للعربي (يمين) و LTR لغيره (يسار)، ويتغير مع لغة النص."""
        direction = detect_direction(ed.toPlainText())
        opt = ed.document().defaultTextOption()
        align = Qt.AlignRight if direction == Qt.RightToLeft else Qt.AlignLeft
        if opt.textDirection() != direction or opt.alignment() != align:
            opt.setTextDirection(direction)
            opt.setAlignment(align)
            ed.document().setDefaultTextOption(opt)

    # ---------- الرسم ----------
    def paintEvent(self, e):
        s, g = self.s, self.g
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(OUTER))

        def R(t):
            return QRectF(t[0] * s, t[1] * s, t[2] * s, t[3] * s)

        rc, rp = 34 * s, 10 * K * s
        p.fillPath(corner_path(R(g["card"]), rc, rc, rc, rc), QColor(CARD))
        dx, dy, dw = g["divider"]
        p.fillRect(QRectF(dx * s, dy * s, dw * s, max(1.0, s)), QColor(LINE))
        p.fillPath(corner_path(R(g["in"]), rp, rp, rp, rp), QColor(PANEL))
        p.fillPath(corner_path(R(g["out"]), tl=rp, tr=rp), QColor(PANEL))  # الأسفل ملتصق بالأزرار

    # ---------- السلوك ----------
    def toggle_mode(self):
        self.mode = "ar2en" if self.mode == "en2ar" else "en2ar"
        self.mode_btn.set_art(self.art_en2ar if self.mode == "en2ar" else self.art_ar2en)
        self.mode_btn.fallback = "EN → AR" if self.mode == "en2ar" else "AR → EN"

    def do_convert(self):
        self.output.setPlainText(convert(self.input.toPlainText(), self.mode))

    def paste_text(self):
        self.input.setPlainText(QApplication.clipboard().text())
        self.paste_btn.flash()

    def copy_text(self):
        QApplication.clipboard().setText(self.output.toPlainText())
        self.copy_btn.flash()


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