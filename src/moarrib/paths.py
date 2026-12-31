"""مسارات الموارد — تعمل في التطوير وداخل نسخة PyInstaller."""
import sys
from pathlib import Path


def resource_path(rel: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent.parent))
    return base / rel


ASSETS_UI = resource_path("assets/ui")                              # ملفات SVG الخاصة بالواجهة
APP_ICON = resource_path("assets/app.ico")                          # أيقونة التطبيق
FONT_FILE = resource_path("fonts/IBMPlexSansArabic-Medium.ttf")     # الخط الأساسي (اختياري)
