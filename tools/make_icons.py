#!/usr/bin/env python3
"""
tools/make_icons.py — يجهّز صور التطبيق والمثبّت داخل assets/ (ألوان الواجهة الجديدة).

 - يقرأ assets/app_source.png (الصورة المصدرية) ويستخرج منها:
       app.ico            أيقونة ويندوز متعددة الأحجام
       wizard_large.bmp   صورة Inno Setup الجانبية (164x314)
       wizard_small.bmp   صورة Inno Setup العلوية (55x55)
 - أي صورة غير موجودة تُنشأ تلقائياً (حتى app_source.png نفسها إن لم توجد).
 - أي صورة موجودة مسبقاً في assets/ تُتخطى ولا تُكتب فوقها ولا تُعدَّل.
 - النصوص المولَّدة تستخدم الخط fonts/IBMPlexSansArabic-Medium.ttf.

التشغيل:  python tools/make_icons.py
(لإعادة توليد صورة بالألوان الجديدة احذف ملفها القديم من assets ثم شغّل السكربت.)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import utils  # noqa: E402
from utils import ASSETS, log, skip_if_exists  # noqa: E402

# ألوان الواجهة الجديدة
BG, CARD, CREAM, YELLOW, LABEL = "#111f4a", "#152456", "#fcf1d0", "#ffd578", "#aab4d6"

SOURCE = ASSETS / "app_source.png"
ICO = ASSETS / "app.ico"
WIZ_LARGE = ASSETS / "wizard_large.bmp"
WIZ_SMALL = ASSETS / "wizard_small.bmp"

ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]


# ---------------- التوليد ----------------
def make_source(path: Path, size: int = 1024) -> None:
    """أيقونة افتراضية: مربع كحلي بزوايا دائرية وحرف «م» كريمي وشريط أصفر."""
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QColor, QPainterPath

    family = utils.load_font_family()
    img = utils.new_image(size, size)
    p = utils.painter_for(img)

    bg = QPainterPath()
    bg.addRoundedRect(QRectF(0, 0, size, size), size * 0.22, size * 0.22)
    p.fillPath(bg, QColor(BG))

    # شريط أصفر سفلي يلمّح لحرف الكشيدة في الشعار
    bar = QPainterPath()
    bar.addRoundedRect(QRectF(size * 0.24, size * 0.76, size * 0.52, size * 0.045),
                       size * 0.022, size * 0.022)
    p.fillPath(bar, QColor(YELLOW))

    utils.draw_text_centered(p, "م", size * 0.5, size * 0.47, family, int(size * 0.62), CREAM)
    p.end()
    img.save(str(path), "PNG")
    log(f"{path.name}: تم إنشاؤه", "ok")


def _load_source_qimage():
    from PySide6.QtGui import QImage

    img = QImage(str(SOURCE))
    if img.isNull():
        raise RuntimeError(f"تعذر قراءة {SOURCE}")
    return img


def make_ico(path: Path) -> None:
    from PIL import Image

    src = Image.open(SOURCE).convert("RGBA")
    side = max(src.size)  # نجعلها مربعة بدون تشويه
    if src.size[0] != src.size[1]:
        sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        sq.paste(src, ((side - src.width) // 2, (side - src.height) // 2))
        src = sq
    sizes = [(s, s) for s in ICO_SIZES if s <= side] or [(side, side)]
    src.save(path, format="ICO", sizes=sizes)
    log(f"{path.name}: تم إنشاؤه ({', '.join(str(s[0]) for s in sizes)}px)", "ok")


def _save_bmp(qimg, path: Path) -> None:
    utils.qimage_to_pil(qimg).convert("RGB").save(path, format="BMP")


def make_wizard_large(path: Path) -> None:
    """164x314: خلفية كحلية + الأيقونة + اسم التطبيق + الشعار الفرعي."""
    from PySide6.QtCore import QRectF

    family = utils.load_font_family()
    w, h = 164, 314
    img = utils.new_image(w, h, BG)
    p = utils.painter_for(img)
    icon = _load_source_qimage()
    p.drawImage(QRectF((w - 104) / 2, 52, 104, 104), icon)
    utils.draw_text_centered(p, "معرب", w / 2, 190, family, 30, CREAM)
    utils.draw_text_centered(p, "Moarrib", w / 2, 216, family, 14, YELLOW)
    utils.draw_text_centered(p, "اكتب صح، حتى", w / 2, 258, family, 12, LABEL)
    utils.draw_text_centered(p, "لو كتبت غلط.", w / 2, 276, family, 12, LABEL)
    p.end()
    _save_bmp(img, path)
    log(f"{path.name}: تم إنشاؤه", "ok")


def make_wizard_small(path: Path) -> None:
    """55x55: الأيقونة على خلفية بيضاء (تظهر في ترويسة المثبّت الفاتحة)."""
    from PySide6.QtCore import QRectF

    img = utils.new_image(55, 55, "#ffffff")
    p = utils.painter_for(img)
    p.drawImage(QRectF(4, 4, 47, 47), _load_source_qimage())
    p.end()
    _save_bmp(img, path)
    log(f"{path.name}: تم إنشاؤه", "ok")


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    utils.ensure_qt()

    # 1) الصورة المصدرية أولاً (الباقي يُشتق منها)
    if not skip_if_exists(SOURCE):
        make_source(SOURCE)

    # 2) باقي الصور: يُنشأ المفقود فقط
    for target, maker in ((ICO, make_ico), (WIZ_LARGE, make_wizard_large),
                          (WIZ_SMALL, make_wizard_small)):
        if not skip_if_exists(target):
            maker(target)

    log("انتهى تجهيز الصور.", "ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
