"""تحميل ملفات SVG وقصّها تلقائياً على حدود المحتوى الفعلي."""
import re
import sys

from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

from .paths import ASSETS_UI


def warn(msg: str) -> None:
    try:
        print(f"[Moarrib] {msg}", file=sys.stderr)
    except Exception:  # نسخة --windowed بلا stderr
        pass


class SvgArt:
    """ملف SVG مقصوص على حدود رسمه (مهما كانت لوحة التصدير)."""

    def __init__(self, name: str, default_aspect: float = 1.0, recolor: dict = None):
        """recolor: {لون_قديم: لون_جديد} لاستبدال ألوان الملف (مثلاً للتمرير)."""
        self.name = name
        self.default_aspect = default_aspect
        self.ok = False
        self.bounds = QRectF()
        path = ASSETS_UI / name
        if not path.exists():
            warn(f"ملف مفقود: {path}")
            return
        data = path.read_bytes()
        for old, new in (recolor or {}).items():
            data = re.sub(re.escape(old.encode()), new.encode(), data, flags=re.IGNORECASE)
        self._renderer = QSvgRenderer(data)
        if not self._renderer.isValid():
            warn(f"ملف SVG غير صالح: {path}")
            return
        self._measure()
        self.ok = self.bounds.width() > 0
        if not self.ok:
            warn(f"تعذر قياس محتوى: {path}")

    def _measure(self) -> None:
        vb = self._renderer.viewBoxF()
        k = 1024 / max(vb.width(), vb.height())
        w, h = max(1, round(vb.width() * k)), max(1, round(vb.height() * k))
        img = QImage(w, h, QImage.Format_ARGB32)
        img.fill(0)
        p = QPainter(img)
        self._renderer.render(p, QRectF(0, 0, w, h))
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
        return self.bounds.width() / self.bounds.height() if self.ok else self.default_aspect

    def draw(self, painter: QPainter, rect: QRectF) -> None:
        if self.ok:
            self._renderer.setViewBox(self.bounds)
            self._renderer.render(painter, rect)
