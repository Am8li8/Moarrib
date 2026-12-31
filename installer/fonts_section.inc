; fonts_section.inc - تثبيت الخط الأساسي واستخدامه في واجهة المثبّت
; يُضمَّن من installer.iss فقط إذا كان الخط موجوداً في fonts\

[Files]
; 1) تثبيت الخط على النظام ليستخدمه التطبيق
Source: "..\fonts\{#FontFile}"; DestDir: "{autofonts}"; FontInstall: "{#FontName}"; Flags: onlyifdoesntexist uninsneveruninstall
; 2) نسخة مؤقتة لعرض واجهة المثبّت نفسه بالخط
Source: "..\fonts\{#FontFile}"; Flags: dontcopy

[Code]
const
  FR_PRIVATE = $10;

function AddFontResourceEx(lpszFilename: String; fl: Cardinal; pdv: Cardinal): Integer;
  external 'AddFontResourceExW@gdi32.dll stdcall';
function RemoveFontResourceEx(lpszFilename: String; fl: Cardinal; pdv: Cardinal): Boolean;
  external 'RemoveFontResourceExW@gdi32.dll stdcall';

var
  SetupFontPath: String;
  SetupFontLoaded: Boolean;

procedure InitializeWizard();
begin
  ExtractTemporaryFile('{#FontFile}');
  SetupFontPath := ExpandConstant('{tmp}\{#FontFile}');
  SetupFontLoaded := AddFontResourceEx(SetupFontPath, FR_PRIVATE, 0) > 0;
  if SetupFontLoaded then
    WizardForm.Font.Name := '{#FontName}';
end;

procedure DeinitializeSetup();
begin
  if SetupFontLoaded then
    RemoveFontResourceEx(SetupFontPath, FR_PRIVATE, 0);
end;
