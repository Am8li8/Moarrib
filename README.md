# معرب (Moarrib) — اكتب صح، حتى لو كتبت غلط

يحوّل النص المكتوب بتخطيط لوحة المفاتيح الخاطئ (مثل `lvpfh` ← `مرحبا`) والعكس، اعتماداً على جدول تخطيط محفوظ داخل `src/app.py` (`EN_TO_AR`). الواجهة بـ PySide6.

## 📦 دليل الإضافة (Extension)

لو عايز تعرف تفاصيل إضافة معرّب، وطريقة استخدامها وتشغيلها، راجع دليل الإضافة من هنا:

[Extension README](https://github.com/Am8li8/Moarrib/blob/main/extension/README.md)

## الاستخدام
- اكتب أو الصق النص في الحقل العلوي، ثم اضغط **تحويل** أو `Ctrl+Enter`.
- الزر البنفسجي يبدّل الاتجاه (إنجليزي إلى عربي / عربي إلى إنجليزي).
- اتجاه النص (RTL/LTR) يتبع لغته في الحقلين.

## التشغيل أثناء التطوير
```bat
pip install -r requirements.txt
python src\app.py
```

## البناء (ويندوز)
1. ضع الخط `IBMPlexSansArabic-Medium.ttf` داخل `fonts\`.
2. (اختياري) ضع صورتك المصدرية `assets\app_source.png` (يفضّل 1024×1024).
3. ثبّت [Inno Setup 6.3+](https://jrsoftware.org/isdl.php) و Python 3.10+.
4. شغّل `build.bat`.

الناتج في `release\`:
- `release\dist\Moarrib\Moarrib.exe` — التطبيق.
- `release\Moarrib-Setup-<الإصدار>.exe` — المثبّت.

لتغيير رقم الإصدار عدّل `APP_VERSION` في `build.bat`.

## الصور والأيقونات (`tools/make_icons.py`)
يولّد ما ينقص من: `app_source.png` و `app.ico` و `wizard_large.bmp` و `wizard_small.bmp` داخل `assets\`، ويشتقها من `app_source.png`.

**أي ملف موجود مسبقاً يُتخطى ولا يُكتب فوقه ولا يُعدَّل.** لإعادة توليد ملف احذفه ثم شغّل السكربت.

النصوص المولَّدة تستخدم الخط `fonts\IBMPlexSansArabic-Medium.ttf`.

## الهيكلة
```text
build.bat · requirements*.txt · README.md
src/app.py            التطبيق
assets/               app_source.png, app.ico, wizard_*.bmp
assets/ui/            شعارات وأيقونات الواجهة (SVG) — أضف paste.svg و copy.svg هنا
fonts/                الخط الأساسي
installer/            installer.iss, fonts_section.inc
tools/                make_icons.py, utils.py
release/              يُنشأ عند البناء
```

## ملاحظات
- المثبّت يثبّت الخط ويعرض واجهته به. الترجمة العربية لـ Inno غير رسمية؛ ضع `Arabic.isl` في `Languages` داخل مجلد Inno Setup وستُضاف تلقائياً.
- أيقونتا اللصق والنسخ: ضعهما في `assets\ui\` باسم `paste.svg` و `copy.svg`، وإلى ذلك الحين يظهر نص بديل.
