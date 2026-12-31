"""الألوان والأبعاد.

كل الأبعاد بـ «وحدات التصميم» = 2.5 بكسل من صورة التصميم moarrib1.png
(النافذة WIN_W × WIN_H وحدة، وتُضرب في المعامل s عند العرض).
"""
import os

from PySide6.QtCore import QSettings
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from .paths import FONT_FILE

# ---- الألوان ----
BG, PANEL, FIELD, TEXT = "#111318", "#1c2028", "#343b48", "#e5e7eb"
FIELD_HOVER, FIELD_PRESS = "#3d4555", "#2b313c"
# لون كلمتي «لصق» و«نسخ» عند التمرير وعند الضغط (يتغير لون الكلمة نفسها)
ACTION_HOVER, ACTION_PRESS = "#a5b4fc", "#7c88e8"

# ---- النافذة ----
WIN_W, WIN_H = 880, 740

# ---- الترويسة ----
LANG_SWITCH = dict(x=50, y=50, w=273.2)           # مفتاح الاتجاه
BRAND = dict(right=830, y=50, w=226.4)            # الشعار + الفاصل + النص الفرعي

# ---- اللوحتان ----
PANEL_X, PANEL_W, PANEL_H = 50, 780, 232
IN_Y, OUT_Y = 204, 457.6
BORDER = 14                                       # سماكة إطار اللوحة حول الحقل
R_PANEL, R_FIELD = 27.2, 22.4                     # أنصاف أقطار الزوايا (خارجي / الحقل)

# ---- لسان «تحويل» (ملتصق بأسفل لوحة الإدخال من اليسار) ----
TAB = dict(x=84.8, y=380.8, w=135.6, h=55.2, border=5.6, r_out=13.6, r_in=11.2)
TAHWEEL_W = 73.2

# ---- نصا «لصق» و«نسخ» داخل الحقلين: (x, y, العرض) ----
PASTE, COPY = (102.4, 245.2, 49.2), (102.0, 501.2, 34.0)

# ---- منطقتا الكتابة (تتجنب النصين أعلاه واللسان) ----
EDIT_IN = (72, 278, 736, 98)
EDIT_OUT = (72, 534, 736, 129)
FONT_UNITS = 16                                   # حجم خط الكتابة
ACTION_PAD = 5                                    # هامش منطقة نقر «لصق» و«نسخ» حول النص

# ---- هندسة قرص مفتاح الاتجاه داخل ملف SVG (وحدات الملف 2500×2500) — للتمييز عند التمرير ----
SWITCH_PILL = dict(left_x=143.15, right_x=1200.69, y=1044.76, w=1156.16, h=410.47)

# ---- حجم النافذة ----
SCALE_MIN, SCALE_MAX, SCALE_STEP = 0.6, 1.3, 0.05
SCALE_AUTO_MAX = 0.85                             # أقصى حجم تلقائي (التكبير اليدوي بـ Ctrl +)


def _settings() -> QSettings:
    return QSettings("Moarrib", "Moarrib")


def clamp_scale(s: float) -> float:
    return round(max(SCALE_MIN, min(SCALE_MAX, s)), 2)


def auto_scale() -> float:
    """حجم تلقائي يناسب ارتفاع الشاشة (لا يتجاوز SCALE_AUTO_MAX)."""
    screen = QApplication.primaryScreen()
    h = screen.availableGeometry().height() if screen else WIN_H
    return clamp_scale(min(SCALE_AUTO_MAX, (h - 130) / WIN_H))


def saved_scale():
    value = _settings().value("ui_scale")
    try:
        return clamp_scale(float(value)) if value is not None else None
    except (TypeError, ValueError):
        return None


def save_scale(s) -> None:
    """يحفظ تفضيل الحجم (s=None يعني العودة للحجم التلقائي)."""
    if s is None:
        _settings().remove("ui_scale")
    else:
        _settings().setValue("ui_scale", float(s))


def pick_scale() -> float:
    """MOARRIB_SCALE (للتجربة) ← الحجم المحفوظ ← الحجم التلقائي."""
    env = os.environ.get("MOARRIB_SCALE")
    if env:
        try:
            return clamp_scale(float(env))
        except ValueError:
            pass
    return saved_scale() or auto_scale()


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
