; installer.iss - مثبّت معرب (Moarrib)
; يُشغَّل عبر build.bat بعد بناء PyInstaller إلى build\dist\Moarrib

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#define AppName   "Moarrib"
#define AppExe    "Moarrib.exe"
#define AppAuthor "Malek ElMasry (Am8li8)"

; ---- إضافة المتصفح ----
; بعد نشر الإضافة في Chrome Web Store ضع رقمها هنا (32 حرفاً) بإزالة الفاصلة المنقوطة:
; فيُسجَّل التثبيت التلقائي في ويندوز (يتطلب تثبيتاً بصلاحيات المسؤول، ويطلب Chrome موافقة المستخدم مرة).
;#define ChromeExtId "ضع_رقم_الإضافة_هنا"

; معمارية 64-bit: x64compatible في Inno 6.3+، و x64 في الإصدارات الأقدم
#if Ver >= EncodeVer(6, 3, 0)
  #define Arch "x64compatible"
#else
  #define Arch "x64"
#endif

; الخط الأساسي (اختياري): إن وُجد في fonts\ يُثبَّت ويُستخدم في واجهة المثبّت
#define FontFile "IBMPlexSansArabic-Medium.ttf"
#define FontName "IBM Plex Sans Arabic Medium"
#if FileExists(SourcePath + "..\fonts\" + FontFile)
  #define HasFont
#endif

[Setup]
AppId={{B7A4E6C2-5D1F-4E8A-9C3B-2F6A1D0E7B94}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppAuthor}
AppCopyright=Copyright (C) 2026 {#AppAuthor}
VersionInfoCompany={#AppAuthor}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\release
OutputBaseFilename={#AppName}-Setup-{#AppVersion}
SetupIconFile=..\assets\app.ico
UninstallDisplayIcon={app}\{#AppExe}
WizardStyle=modern
WizardImageFile=..\assets\wizard_large.bmp
WizardSmallImageFile=..\assets\wizard_small.bmp
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed={#Arch}
ArchitecturesInstallIn64BitMode={#Arch}
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
; الترجمة العربية غير رسمية: تُضاف تلقائياً إن وضعتَ Arabic.isl في مجلد Languages
#if FileExists(CompilerPath + "Languages\Arabic.isl")
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"
#endif

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "installext"; Description: "Install the Moarrib browser extension (Chrome / Edge)"; GroupDescription: "Browser extension:"

[Files]
Source: "..\build\dist\{#AppName}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; ملفات الإضافة تُنسخ إلى {app}\extension (المتصفح يقرأ الإضافة من هذا المجلد)
Source: "..\extension\*"; DestDir: "{app}\extension"; Flags: ignoreversion recursesubdirs createallsubdirs; Tasks: installext

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon
Name: "{autoprograms}\{#AppName} - Browser extension setup"; Filename: "{app}\extension\install_extension.cmd"; IconFilename: "{app}\{#AppExe}"; Tasks: installext

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\extension\install_extension.cmd"; Description: "Add the extension to Chrome / Edge now"; Flags: nowait postinstall skipifsilent runhidden; Tasks: installext

#ifdef ChromeExtId
[Registry]
; تثبيت من Chrome Web Store عبر سجل ويندوز (مسموح من المتجر فقط). 32bit = مفتاح Wow6432Node الذي يقرأه Chrome.
Root: HKLM; Subkey: "Software\Google\Chrome\Extensions\{#ChromeExtId}"; ValueType: string; ValueName: "update_url"; ValueData: "https://clients2.google.com/service/update2/crx"; Flags: uninsdeletekey 32bit; Check: IsAdminInstallMode; Tasks: installext
#endif

#ifdef HasFont
  #include "fonts_section.inc"
#endif
