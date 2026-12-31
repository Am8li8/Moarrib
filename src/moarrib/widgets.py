"""عناصر الواجهة المخصصة: نصوص SVG، أزرار النص، لسان التحويل، ومفتاح الاتجاه.

كل عنصر يعرف إعادة ترتيب نفسه عند تغيير الحجم (apply_scale) ويستجيب للتمرير بانتقال ناعم.
"""
from PySide6.QtCore import QPointF, QRectF, QTimer, QVariantAnimation, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from . import theme
from .converter import AR2EN, EN2AR
from .shapes import corner_path
from .svgart import SvgArt

HINTS = QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform


class HoverFade:
    """انتقال ناعم للتمرير: self._h من 0 (بلا تمرير) إلى 1 (تمرير كامل)."""

    def _init_hover(self, duration: int = 120) -> None:
        self._h = 0.0
        self._hanim = QVariantAnimation(self, duration=duration)
        self._hanim.valueChanged.connect(self._on_h)

    def _on_h(self, v) -> None:
        self._h = float(v)
        self.update()

    def _fade_to(self, target: float) -> None:
        self._hanim.stop()
        self._hanim.setStartValue(self._h)
        self._hanim.setEndValue(float(target))
        self._hanim.start()


class ArtWidget(QWidget):
    """يعرض ملف SVG مقصوصاً بنسبته الأصلية. الإحداثيات بوحدات التصميم × المعامل s."""

    def __init__(self, art: SvgArt, parent, s: float):
        super().__init__(parent)
        self.art, self.s = art, s
        self._x = self._y = self._w = 0.0
        self._right = False
        self._pad_units = 0.0
        self.pad = 0
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)

    def place(self, x: float, y: float, w: float, right: bool = False, pad: float = 0.0) -> None:
        """(x, y) الزاوية العلوية اليسرى، أو اليمنى إن كان right=True؛ w العرض (الارتفاع من النسبة)."""
        self._x, self._y, self._w, self._right, self._pad_units = x, y, w, right, pad
        self.apply_scale(self.s)

    def apply_scale(self, s: float) -> None:
        self.s = s
        self.pad = round(self._pad_units * s)
        x = self._x - (self._w if self._right else 0)
        pw, ph = self._w * s, self._w * s / self.art.aspect
        self.setGeometry(round(x * s) - self.pad, round(self._y * s) - self.pad,
                         round(pw) + 2 * self.pad, round(ph) + 2 * self.pad)
        self.update()

    def _art_rect(self) -> QRectF:
        return QRectF(self.rect()).adjusted(self.pad, self.pad, -self.pad, -self.pad)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHints(HINTS)
        self.art.draw(p, self._art_rect())


class ActionLabel(HoverFade, ArtWidget):
    """كلمة قابلة للنقر («لصق» / «نسخ»): يتغير لون الكلمة نفسها بانتقال ناعم عند التمرير،
    ويزداد عمقاً عند الضغط، وتظهر ✓ لحظة بعد التنفيذ."""
    clicked = Signal()

    def __init__(self, art: SvgArt, art_hover: SvgArt, art_press: SvgArt, parent, s: float):
        super().__init__(art, parent, s)
        self._art_hover, self._art_press = art_hover, art_press
        self._init_hover()
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)
        self.setCursor(Qt.PointingHandCursor)
        self._pressed = self._done = False

    def flash(self) -> None:
        self._done = True
        self.update()
        QTimer.singleShot(1200, self._reset)

    def _reset(self) -> None:
        self._done = False
        self.update()

    def enterEvent(self, _e) -> None:
        self._fade_to(1)

    def leaveEvent(self, _e) -> None:
        self._pressed = False
        self._fade_to(0)

    def mousePressEvent(self, e) -> None:
        if e.button() == Qt.LeftButton:
            self._pressed = True
            self.update()

    def mouseReleaseEvent(self, e) -> None:
        was, self._pressed = self._pressed, False
        self.update()
        if was and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHints(HINTS)
        r = self._art_rect()
        if self._done:  # علامة ✓ مرسومة بالمتجهات (لا تحتاج خطاً)
            pen = QPen(QColor(theme.ACTION_HOVER), max(2.0, r.height() * 0.1), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            p.setPen(pen)
            c, h = r.center(), r.height() * 0.28
            p.drawPolyline([c + QPointF(-h * 1.1, 0), c + QPointF(-h * 0.25, h * 0.85), c + QPointF(h * 1.3, -h * 0.9)])
            return
        if self._pressed:
            self._art_press.draw(p, r)
            return
        if self._h < 1.0:
            p.setOpacity(1.0 - self._h)
            self.art.draw(p, r)
        if self._h > 0.0:
            p.setOpacity(self._h)
            self._art_hover.draw(p, r)


class ConvertTab(HoverFade, QWidget):
    """لسان «تحويل»: إطار بلون الخلفية يقتطع من اللوحة، وبداخله جسم بلون الحقل ونص SVG.
    التمرير والنقر يعملان على الجسم الداخلي فقط (لا على الإطار الداكن)."""
    clicked = Signal()

    def __init__(self, art: SvgArt, parent, s: float):
        super().__init__(parent)
        self._init_hover()
        self.art, self.s = art, s
        self._pressed = self._over = False
        self.setMouseTracking(True)
        self.apply_scale(s)

    def apply_scale(self, s: float) -> None:
        self.s = s
        t = theme.TAB
        self.setGeometry(round(t["x"] * s), round(t["y"] * s), round(t["w"] * s), round(t["h"] * s))
        self.update()

    def _inner(self) -> QRectF:
        b = theme.TAB["border"] * self.s
        return QRectF(b, b, self.width() - 2 * b, self.height() - b)   # الأسفل ملتصق بحافة اللوحة

    def _inside(self, pos) -> bool:
        r, t = self._inner(), theme.TAB
        return corner_path(r, tl=t["r_in"] * self.s, tr=t["r_in"] * self.s).contains(QPointF(pos))

    def mouseMoveEvent(self, e) -> None:
        inside = self._inside(e.position())
        if inside != self._over:
            self._over = inside
            self.setCursor(Qt.PointingHandCursor if inside else Qt.ArrowCursor)
            self._fade_to(1.0 if inside else 0.0)

    def leaveEvent(self, _e) -> None:
        self._pressed = self._over = False
        self.setCursor(Qt.ArrowCursor)
        self._fade_to(0)

    def mousePressEvent(self, e) -> None:
        if e.button() == Qt.LeftButton and self._inside(e.position()):
            self._pressed = True
            self.update()

    def mouseReleaseEvent(self, e) -> None:
        was, self._pressed = self._pressed, False
        self.update()
        if was and self._inside(e.position()):
            self.clicked.emit()

    @staticmethod
    def _mix(a: str, b: str, k: float) -> QColor:
        ca, cb = QColor(a), QColor(b)
        return QColor(round(ca.red() + (cb.red() - ca.red()) * k), round(ca.green() + (cb.green() - ca.green()) * k),
                      round(ca.blue() + (cb.blue() - ca.blue()) * k))

    def paintEvent(self, _event) -> None:
        s, t = self.s, theme.TAB
        p = QPainter(self)
        p.setRenderHints(HINTS)
        outer = QRectF(self.rect())
        p.fillPath(corner_path(outer, tl=t["r_out"] * s, tr=t["r_out"] * s), QColor(theme.BG))
        inner = self._inner()
        fill = QColor(theme.FIELD_PRESS) if self._pressed else self._mix(theme.FIELD, theme.FIELD_HOVER, self._h)
        p.fillPath(corner_path(inner, tl=t["r_in"] * s, tr=t["r_in"] * s), fill)
        w = theme.TAHWEEL_W * s
        h = w / self.art.aspect
        c = inner.center()
        self.art.draw(p, QRectF(c.x() - w / 2, c.y() - h / 2, w, h))


class LangSwitch(HoverFade, QWidget):
    """مفتاح الاتجاه (كبسولة بخيارين). النقر على النصف غير المحدد يبدّل الاتجاه، مع انتقال ناعم.
    التمرير يظهر فقط على الخيار غير المحدد (وعليه فقط تظهر يد النقر)."""
    modeChanged = Signal(str)

    def __init__(self, art_en_ar: SvgArt, art_ar_en: SvgArt, parent, s: float):
        super().__init__(parent)
        self._init_hover()
        self._arts = {EN2AR: art_en_ar, AR2EN: art_ar_en}
        self.mode = EN2AR
        self._t = 0.0                 # 0 = EN→AR (القرص يساراً)، 1 = AR→EN (القرص يميناً)
        self._side = None             # الجهة التي يقف عليها المؤشر
        self.s = s
        self.setMouseTracking(True)
        self._anim = QVariantAnimation(self, duration=160)
        self._anim.valueChanged.connect(self._on_anim)
        self.apply_scale(s)

    def apply_scale(self, s: float) -> None:
        self.s = s
        cfg = theme.LANG_SWITCH
        art = self._arts[EN2AR]
        self.setGeometry(round(cfg["x"] * s), round(cfg["y"] * s),
                         round(cfg["w"] * s), round(cfg["w"] * s / art.aspect))
        self.update()

    def _on_anim(self, v) -> None:
        self._t = float(v)
        self.update()

    def set_mode(self, mode: str, animate: bool = True) -> None:
        if mode == self.mode:
            return
        self.mode = mode
        end = 1.0 if mode == AR2EN else 0.0
        if animate:
            self._anim.stop()
            self._anim.setStartValue(self._t)
            self._anim.setEndValue(end)
            self._anim.start()
        else:
            self._t = end
            self.update()
        self._update_hover()
        self.modeChanged.emit(mode)

    def _side_at(self, x: float) -> str:
        return EN2AR if x < self.width() / 2 else AR2EN

    def _update_hover(self) -> None:
        active = self._side is not None and self._side != self.mode
        self.setCursor(Qt.PointingHandCursor if active else Qt.ArrowCursor)
        self._fade_to(1.0 if active else 0.0)

    def mouseMoveEvent(self, e) -> None:
        side = self._side_at(e.position().x())
        if side != self._side:
            self._side = side
            self._update_hover()

    def leaveEvent(self, _e) -> None:
        self._side = None
        self._update_hover()

    def mouseReleaseEvent(self, e) -> None:
        if e.button() == Qt.LeftButton and self.rect().contains(e.position().toPoint()):
            self.set_mode(self._side_at(e.position().x()))

    def _pill_rect(self, side: str, r: QRectF) -> QRectF:
        """موضع قرص الخيار داخل الكبسولة (من هندسته في ملف SVG)."""
        b, g = self._arts[EN2AR].bounds, theme.SWITCH_PILL
        kx, ky = r.width() / b.width(), r.height() / b.height()
        x = g["left_x"] if side == EN2AR else g["right_x"]
        return QRectF((x - b.x()) * kx, (g["y"] - b.y()) * ky, g["w"] * kx, g["h"] * ky)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHints(HINTS)
        r = QRectF(self.rect())
        a_en, a_ar = self._arts[EN2AR], self._arts[AR2EN]
        if self._t < 1.0:
            p.setOpacity(1.0)
            a_en.draw(p, r)
        if self._t > 0.0:
            p.setOpacity(self._t)
            a_ar.draw(p, r)
        p.setOpacity(1.0)
        if self._side and self._side != self.mode and self._h > 0:   # تلميح بنفس شكل القرص
            pr = self._pill_rect(self._side, r)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, round(16 * self._h)))
            p.drawRoundedRect(pr, pr.height() / 2, pr.height() / 2)
