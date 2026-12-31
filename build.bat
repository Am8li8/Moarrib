@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"
set "ROOT=%~dp0"
set "APP_NAME=Moarrib"
set "APP_VERSION=2.0.0"

echo ============================================
echo   بناء معرب (Moarrib) %APP_VERSION%
echo   المطور: Malek ElMasry (Am8li8)
echo ============================================

where python >nul 2>&1 || (echo [خطأ] Python غير مثبّت أو لم يُضَف إلى PATH. ثبّته من python.org وعلّم على Add Python to PATH & goto :err)

rem تحذير: المسارات التي فيها مسافات أو حروف عربية قد تسبب مشاكل في أدوات البناء
python -c "import sys; p=sys.argv[1]; sys.exit(0 if (p.isascii() and ' ' not in p) else 1)" "%ROOT%" || (
  echo [تنبيه] مسار المشروع فيه مسافات أو حروف غير إنجليزية: %ROOT%
  echo         الأفضل نقل المجلد إلى مكان مثل C:\Projects\Moarrib ثم إعادة التشغيل.
  pause
)

echo.
echo [1/3] تثبيت المتطلبات...
python -m pip install -r "%ROOT%requirements-build.txt" || goto :err

if not exist "%ROOT%fonts\IBMPlexSansArabic-Medium.ttf" echo [تنبيه] الخط IBMPlexSansArabic-Medium.ttf غير موجود في fonts — سيعمل البرنامج بخط ويندوز البديل.
if not exist "%ROOT%assets\app.ico" echo [تنبيه] assets\app.ico غير موجود — سيُبنى البرنامج بأيقونة افتراضية.

echo [2/3] بناء البرنامج (PyInstaller)...
if exist "%ROOT%build" rmdir /s /q "%ROOT%build"
set "PYI_ARGS=--noconfirm --clean --windowed --name %APP_NAME% --paths "%ROOT%src" --add-data "%ROOT%assets;assets" --add-data "%ROOT%fonts;fonts" --distpath "%ROOT%build\dist" --workpath "%ROOT%build\work" --specpath "%ROOT%build""
if exist "%ROOT%assets\app.ico" goto :withicon
python -m PyInstaller %PYI_ARGS% "%ROOT%src\main.py" || goto :err
goto :built
:withicon
python -m PyInstaller %PYI_ARGS% --icon "%ROOT%assets\app.ico" "%ROOT%src\main.py" || goto :err
:built

if not exist "%ROOT%release" mkdir "%ROOT%release"

echo [3/3] إنشاء النسخة المحمولة (ZIP) وملف التثبيت...
powershell -NoProfile -Command "Compress-Archive -Path '%ROOT%build\dist\%APP_NAME%' -DestinationPath '%ROOT%release\%APP_NAME%-Portable.zip' -Force" || goto :err

set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
if exist "%ISCC%" (
  "%ISCC%" "/DAppVersion=%APP_VERSION%" "%ROOT%installer\installer.iss" || goto :err
) else (
  echo [تنبيه] Inno Setup غير مثبّت — تم تخطي ملف التثبيت. النسخة المحمولة جاهزة.
)

echo.
echo ============================================
echo  تم! الملفات الجاهزة داخل المجلد:  release
echo ============================================
explorer "%ROOT%release"
pause
exit /b 0

:err
echo.
echo حدث خطأ أثناء البناء، راجع الرسائل أعلاه.
pause
exit /b 1
