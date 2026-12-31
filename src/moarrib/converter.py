"""منطق التحويل بين التخطيطين، وكشف اتجاه النص ولغته."""
import re

from PySide6.QtCore import Qt

from .keyboard_layout import AR_TO_EN, EN_TO_AR

EN2AR, AR2EN = "en2ar", "ar2en"


def _compile(table: dict) -> "re.Pattern":
    keys = sorted(table, key=len, reverse=True)  # الأطول أولاً حتى يُلتقط "لا" قبل "ل"
    return re.compile("|".join(re.escape(k) for k in keys))


_RE_EN = _compile(EN_TO_AR)
_RE_AR = _compile(AR_TO_EN)


def convert(text: str, mode: str) -> str:
    """mode: EN2AR (إنجليزي إلى عربي) أو AR2EN (عربي إلى إنجليزي)."""
    if mode == EN2AR:
        return _RE_EN.sub(lambda m: EN_TO_AR[m.group()], text)
    return _RE_AR.sub(lambda m: AR_TO_EN[m.group()], text)


def is_arabic_char(ch: str) -> bool:
    return "\u0600" <= ch <= "\u06ff" or "\u0750" <= ch <= "\u077f" or "\ufb50" <= ch <= "\ufeff"


def detect_direction(text: str):
    """اتجاه عرض النص حسب أول حرف ذي لغة: عربي → RTL، غيره → LTR (الفارغ → RTL)."""
    for ch in text:
        if is_arabic_char(ch):
            return Qt.RightToLeft
        if ch.isalpha():
            return Qt.LeftToRight
    return Qt.RightToLeft


def detect_mode(text: str) -> str:
    """اتجاه التصحيح المناسب لنص ما: حروف عربية أكثر ← AR2EN، وإلا EN2AR."""
    ar = sum(1 for ch in text if is_arabic_char(ch))
    lat = sum(1 for ch in text if ("a" <= ch <= "z") or ("A" <= ch <= "Z"))
    return AR2EN if ar > lat else EN2AR
