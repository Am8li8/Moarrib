"""النافذة الرئيسية."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QKeySequence, QPainter, QShortcut, QTextOption
from PySide6.QtWidgets import QApplication, QPlainTextEdit, QWidget

from . import theme
from .converter import EN2AR, convert, detect_direction
from .shapes import corner_path
from .svgart import SvgArt
from .widgets import ActionLabel, ArtWidget, ConvertTab, LangSwitch

# نسب افتراضية للصور لو كان الملف ناقصاً (حتى لا يختل التخطيط)
ASPECT = {"logo_slogan": 3.58, "paste": 2.2, "copy": 1.52, "tahweel": 3.0, "lang": 4.34}


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        s = self.s = theme.pick_scale()
        self.setWindowTitle("معرب")
        self.setLayoutDirection(Qt.RightToLeft)
        self.mode = EN2AR

        # ---- الترويسة ----
        self.lang = LangSwitch(SvgArt("lang_switch_en_ar.svg", ASPECT["lang"]),
                               SvgArt("lang_switch_ar_en.svg", ASPECT["lang"]), self, s)
        self.lang.modeChanged.connect(self._on_mode)
        self.brand = ArtWidget(SvgArt("logo_slogan.svg", ASPECT["logo_slogan"]), self, s)
        self.brand.place(theme.BRAND["right"], theme.BRAND["y"], theme.BRAND["w"], right=True)

        # ---- منطقتا الكتابة ----
        self.input = self._editor(read_only=False)
        self.output = self._editor(read_only=True)

        # ---- «لصق» و«نسخ» ----
        self.paste_btn = self._action("paste.svg", ASPECT["paste"])
        self.paste_btn.place(*theme.PASTE, pad=theme.ACTION_PAD)
        self.paste_btn.clicked.connect(self.paste_text)
        self.copy_btn = self._action("copy.svg", ASPECT["copy"])
        self.copy_btn.place(*theme.COPY, pad=theme.ACTION_PAD)
        self.copy_btn.clicked.connect(self.copy_text)

        # ---- لسان التحويل (فوق الحقل) ----
        self.tab = ConvertTab(SvgArt("tahweel.svg", ASPECT["tahweel"]), self, s)
        self.tab.clicked.connect(self.do_convert)
        self.tab.raise_()

        for key in ("Ctrl+Return", "Ctrl+Enter"):
            QShortcut(QKeySequence(key), self, activated=self.do_convert)
        # التحكم بحجم الواجهة: Ctrl + / Ctrl - / Ctrl 0 (يُحفظ اختيارك)
        for key in ("Ctrl++", "Ctrl+="):
            QShortcut(QKeySequence(key), self, activated=lambda: self.zoom(+theme.SCALE_STEP))
        QShortcut(QKeySequence("Ctrl+-"), self, activated=lambda: self.zoom(-theme.SCALE_STEP))
        QShortcut(QKeySequence("Ctrl+0"), self, activated=self.reset_zoom)

        self.apply_scale(s)

    # ---------- بناء ----------
    def _action(self, name: str, aspect: float) -> ActionLabel:
        """كلمة إجراء: النص العادي + نسخة بلون التمرير + نسخة بلون الضغط."""
        hover = SvgArt(name, aspect, recolor={theme.TEXT: theme.ACTION_HOVER})
        press = SvgArt(name, aspect, recolor={theme.TEXT: theme.ACTION_PRESS})
        return ActionLabel(SvgArt(name, aspect), hover, press, self, self.s)

    def _editor(self, read_only: bool) -> QPlainTextEdit:
        ed = QPlainTextEdit(self)
        ed.setReadOnly(read_only)
        ed.setFrameShape(QPlainTextEdit.NoFrame)
        # السكرول بار دائماً على اليمين (وليس اليسار حيث «لصق» واللسان)، والتفاف السطر يمنع السكرول الأفقي
        ed.setLayoutDirection(Qt.LeftToRight)
        ed.setLineWrapMode(QPlainTextEdit.WidgetWidth)
        ed.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        opt = QTextOption()
        opt.setTextDirection(Qt.RightToLeft)
        opt.setAlignment(Qt.AlignRight)
        opt.setWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)   # كلمة طويلة بلا مسافات تلتف أيضاً
        ed.document().setDefaultTextOption(opt)
        ed.textChanged.connect(lambda ed=ed: self._apply_direction(ed))
        return ed

    def _style_editor(self, ed: QPlainTextEdit, rect) -> None:
        s = self.s
        x, y, w, h = rect
        ed.setGeometry(round(x * s), round(y * s), round(w * s), round(h * s))
        bar = max(6, round(8 * s))
        ed.setStyleSheet(f"""
            QPlainTextEdit {{ background: transparent; border: none; color: {theme.TEXT};
                selection-background-color: #566077; selection-color: #ffffff; }}
            QScrollBar:vertical {{ background: transparent; width: {bar}px; margin: {round(3 * s)}px 0px; }}
            QScrollBar::handle:vertical {{ background: rgba(229,231,235,60); border-radius: {bar // 2}px; min-height: {round(28 * s)}px; }}
            QScrollBar::handle:vertical:hover {{ background: rgba(229,231,235,120); }}
            QScrollBar::handle:vertical:pressed {{ background: rgba(229,231,235,170); }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; width: 0px; }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
            QScrollBar:horizontal {{ height: 0px; }}
        """)
        f = ed.font()
        f.setPixelSize(max(11, round(theme.FONT_UNITS * s)))
        ed.setFont(f)
        ed.document().setDocumentMargin(4 * s)

    @staticmethod
    def _apply_direction(ed: QPlainTextEdit) -> None:
        """RTL للعربي (يمين) و LTR لغيره (يسار)، ويتغير مع لغة النص."""
        direction = detect_direction(ed.toPlainText())
        opt = ed.document().defaultTextOption()
        align = Qt.AlignRight if direction == Qt.RightToLeft else Qt.AlignLeft
        if opt.textDirection() != direction or opt.alignment() != align:
            opt.setTextDirection(direction)
            opt.setAlignment(align)
            ed.document().setDefaultTextOption(opt)

    # ---------- حجم الواجهة ----------
    def apply_scale(self, s: float) -> None:
        """يعيد ترتيب كل العناصر بالحجم الجديد (مع إبقاء مركز النافذة مكانه)."""
        center = self.geometry().center() if self.isVisible() else None
        self.s = s
        self.setFixedSize(round(theme.WIN_W * s), round(theme.WIN_H * s))
        for widget in (self.lang, self.brand, self.paste_btn, self.copy_btn, self.tab):
            widget.apply_scale(s)
        self._style_editor(self.input, theme.EDIT_IN)
        self._style_editor(self.output, theme.EDIT_OUT)
        if center is not None:
            geo = self.frameGeometry()
            geo.moveCenter(center)
            self.move(geo.topLeft())
        self.update()

    def zoom(self, delta: float) -> None:
        new = theme.clamp_scale(self.s + delta)
        if new != self.s:
            self.apply_scale(new)
            theme.save_scale(new)

    def reset_zoom(self) -> None:
        theme.save_scale(None)
        self.apply_scale(theme.auto_scale())

    # ---------- رسم ----------
    def paintEvent(self, _event) -> None:
        s = self.s
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(theme.BG))

        def rect(x, y, w, h):
            return QRectF(x * s, y * s, w * s, h * s)

        px, pw, ph, b = theme.PANEL_X, theme.PANEL_W, theme.PANEL_H, theme.BORDER
        ro, rf = theme.R_PANEL * s, theme.R_FIELD * s
        # لوحة الإدخال: الزاويتان العلويتان مستديرتان
        p.fillPath(corner_path(rect(px, theme.IN_Y, pw, ph), tl=ro, tr=ro), QColor(theme.PANEL))
        p.fillPath(corner_path(rect(px + b, theme.IN_Y + b, pw - 2 * b, ph - 2 * b), tl=rf, tr=rf), QColor(theme.FIELD))
        # لوحة الناتج: الزاويتان السفليتان مستديرتان
        p.fillPath(corner_path(rect(px, theme.OUT_Y, pw, ph), bl=ro, br=ro), QColor(theme.PANEL))
        p.fillPath(corner_path(rect(px + b, theme.OUT_Y + b, pw - 2 * b, ph - 2 * b), bl=rf, br=rf), QColor(theme.FIELD))

    # ---------- سلوك ----------
    def _on_mode(self, mode: str) -> None:
        self.mode = mode          # تبديل الاتجاه لا يحوّل تلقائياً

    def do_convert(self) -> None:
        self.output.setPlainText(convert(self.input.toPlainText(), self.mode))

    def paste_text(self) -> None:
        self.input.setPlainText(QApplication.clipboard().text())
        self.paste_btn.flash()

    def copy_text(self) -> None:
        QApplication.clipboard().setText(self.output.toPlainText())
        self.copy_btn.flash()
