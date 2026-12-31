# tools/utils.py — دوال مساعدة لأدوات البناء
from __future__ import annotations

import os
import sys
from pathlib import Path

# الرسم يتم بدون نافذة (يعمل على أي جهاز بدون شاشة أيضاً)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
UI_ASSETS = ASSETS / "ui"
FONTS = ROOT / "fonts"
FONT_FILE = FONTS / "IBMPlexSansArabic-Medium.ttf"


def log(msg: str, tag: str = "info") -> None:
    marks = {"info": "[..]", "ok": "[OK]", "skip": "[--]", "warn": "[!!]", "err": "[XX]"}
    print(f"{marks.get(tag, '[..]')} {msg}", flush=True)


def skip_if_exists(path: Path) -> bool:
    """True إن كان الملف موجوداً (جاهزاً مسبقاً) فلا يُكتب فوقه ولا يُعدَّل أبداً."""
    if path.exists():
        log(f"{path.name}: موجود مسبقاً، تم تخطيه (لن يُعدَّل)", "skip")
        return True
    return False


# ---------------- Qt (للرسم وتوليد النصوص العربية بتشكيل صحيح) ----------------
_qt_app = None


def ensure_qt():
    """ينشئ QGuiApplication مرة واحدة ويحمّل الخط الأساسي من fonts/ إن وُجد."""
    global _qt_app
    from PySide6.QtGui import QGuiApplication

    if _qt_app is None:
        _qt_app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    return _qt_app


def load_font_family() -> str:
    """اسم عائلة الخط الأساسي (IBMPlexSansArabic-Medium) أو خط النظام كبديل."""
    from PySide6.QtGui import QFontDatabase

    ensure_qt()
    if FONT_FILE.exists():
        fid = QFontDatabase.addApplicationFont(str(FONT_FILE))
        fams = QFontDatabase.applicationFontFamilies(fid) if fid != -1 else []
        if fams:
            return fams[0]
        log(f"تعذر تحميل الخط {FONT_FILE.name}، سيُستخدم خط النظام", "warn")
    else:
        log(f"الخط {FONT_FILE.name} غير موجود في fonts/، سيُستخدم خط النظام", "warn")
    return "Segoe UI"


def draw_text_centered(painter, text: str, cx: float, cy: float, family: str,
                       pixel_size: int, color: str) -> None:
    """يرسم نصاً (عربي أو غيره) متمركزاً حول النقطة (cx, cy) حسب حدوده الفعلية."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QColor, QFont, QFontMetricsF

    font = QFont(family)
    font.setPixelSize(pixel_size)
    painter.setFont(font)
    painter.setPen(QColor(color))
    br = QFontMetricsF(font).tightBoundingRect(text)
    painter.drawText(QPointF(cx - br.center().x(), cy - br.center().y()), text)


def new_image(w: int, h: int, fill: str | None = None):
    from PySide6.QtGui import QColor, QImage

    img = QImage(w, h, QImage.Format_ARGB32)
    img.fill(QColor(fill) if fill else 0)  # 0 = شفاف
    return img


def painter_for(img):
    from PySide6.QtGui import QPainter

    p = QPainter(img)
    p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing
                     | QPainter.SmoothPixmapTransform)
    return p


def qimage_to_pil(img):
    from PIL import Image
    from PySide6.QtGui import QImage

    img = img.convertToFormat(QImage.Format_RGBA8888)
    return Image.frombuffer("RGBA", (img.width(), img.height()),
                            bytes(img.constBits()), "raw", "RGBA", img.bytesPerLine(), 1)
