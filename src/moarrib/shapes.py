"""أشكال مساعدة للرسم."""
from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainterPath


def corner_path(r: QRectF, tl: float = 0.0, tr: float = 0.0, br: float = 0.0, bl: float = 0.0) -> QPainterPath:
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
