"""نقطة تشغيل برنامج معرب (Moarrib) — Malek ElMasry (Am8li8)."""
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from moarrib.paths import APP_ICON
from moarrib.theme import load_app_font
from moarrib.window import MainWindow


def main() -> int:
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
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
