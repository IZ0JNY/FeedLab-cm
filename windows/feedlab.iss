; cm-FeedLab installer (Inno Setup 6). Built by windows\build.ps1 from build\cm-FeedLab.
#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif

[Setup]
; cm-FeedLab: own AppId, folder, registry key and shortcuts, so it lives next to FeedLab
AppId={{38C267A2-E8A0-4EB4-BDF2-197896FACF35}
AppName=cm-FeedLab
AppVersion={#MyAppVersion}
AppVerName=cm-FeedLab {#MyAppVersion}
AppPublisher=IZ0JNY
AppPublisherURL=https://github.com/IZ0JNY/FeedLab-cm
AppSupportURL=https://github.com/IZ0JNY/FeedLab-cm/issues
DefaultDirName={localappdata}\Programs\cm-FeedLab
DefaultGroupName=cm-FeedLab
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\dist
OutputBaseFilename=cm-FeedLab-Setup-{#MyAppVersion}
SetupIconFile=feedlab.ico
UninstallDisplayIcon={app}\cm-FeedLab-{#MyAppVersion}.ico
; new icon: Explorer refreshes its icons at the end of the install
ChangesAssociations=yes
UninstallDisplayName=cm-FeedLab {#MyAppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
CloseApplications=yes
; an existing FeedLab folder is reported by the [Code] below (one message, with what is kept)
DirExistsWarning=no
VersionInfoVersion={#MyAppVersion}
VersionInfoCompany=IZ0JNY
VersionInfoDescription=cm-FeedLab setup - 23/13/9/6/3 cm feed design
VersionInfoProductName=cm-FeedLab
VersionInfoProductVersion={#MyAppVersion}
VersionInfoCopyright=(c) Ivan De Cesaris IZ0JNY - GPLv3
LicenseFile=..\LICENSE

ShowLanguageDialog=yes
UsePreviousLanguage=no

[Languages]
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
italian.AppComment=Progettazione di feed/illuminatori a microonde
english.AppComment=Microwave feed/illuminator design
italian.InBrowser=nel browser
english.InBrowser=in the browser
italian.AlreadyThere=cm-FeedLab è già presente nella cartella:%n%n%1%n%nI file del programma verranno sovrascritti con questa versione ({#MyAppVersion}). La cartella output, i progetti, le simulazioni e le impostazioni non vengono toccati.%n%nContinuare?
english.AlreadyThere=cm-FeedLab is already in the folder:%n%n%1%n%nThe program files will be overwritten with this version ({#MyAppVersion}). The output folder, projects, simulations and settings are not touched.%n%nContinue?

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Registry]
; language chosen in the installer = default language of the app (changeable in the app sidebar)
Root: HKCU; Subkey: "Software\cm-FeedLab"; ValueType: string; ValueName: "Language"; ValueData: "{language}"; Flags: uninsdeletekey

[InstallDelete]
Type: filesandordirs; Name: "{app}\app"
; clean upgrade: no packages left over from the previous version
Type: filesandordirs; Name: "{app}\python"
; Start-menu entry "in the browser" of a previous install in the other language (recreated below)
Type: files; Name: "{autoprograms}\cm-FeedLab (nel browser).lnk"
Type: files; Name: "{autoprograms}\cm-FeedLab (in the browser).lnk"
; launcher of versions up to 0.4.10 (modified copy of pythonw.exe): no longer used
Type: files; Name: "{app}\python\FeedLab.exe"
; icon of a previous version: every version has its own icon file name (cm-FeedLab-<ver>.ico), so Windows does
; not show the old icon from its cache on the shortcuts and the taskbar
Type: files; Name: "{app}\feedlab.ico"
Type: files; Name: "{app}\cm-FeedLab-*.ico"

[Files]
Source: "..\build\cm-FeedLab\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\cm-FeedLab"; Filename: "{app}\python\pythonw.exe"; Parameters: "-m feedlab.desktop"; WorkingDir: "{app}\app"; IconFilename: "{app}\cm-FeedLab-{#MyAppVersion}.ico"; AppUserModelID: "IZ0JNY.FeedLabCm"; Comment: "{cm:AppComment}"
Name: "{autoprograms}\cm-FeedLab ({cm:InBrowser})"; Filename: "{app}\python\pythonw.exe"; Parameters: "-m feedlab.desktop --browser"; WorkingDir: "{app}\app"; IconFilename: "{app}\cm-FeedLab-{#MyAppVersion}.ico"; AppUserModelID: "IZ0JNY.FeedLabCm"
Name: "{autodesktop}\cm-FeedLab"; Filename: "{app}\python\pythonw.exe"; Parameters: "-m feedlab.desktop"; WorkingDir: "{app}\app"; IconFilename: "{app}\cm-FeedLab-{#MyAppVersion}.ico"; AppUserModelID: "IZ0JNY.FeedLabCm"; Tasks: desktopicon

[Run]
; Windows 10/11: refresh the icon cache, so shortcuts and taskbar show the new icon at once
Filename: "{sys}\ie4uinit.exe"; Parameters: "-show"; Flags: runhidden waituntilterminated skipifdoesntexist
Filename: "{app}\python\pythonw.exe"; Parameters: "-m feedlab.desktop"; WorkingDir: "{app}\app"; Description: "{cm:LaunchProgram,cm-FeedLab}"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\app"

[Code]
// Existing FeedLab folder: say so and ask before overwriting it (classic installer behaviour).
// Only the program files (python\, app\ and the files of the package) are replaced: output\ and everything
// else in the folder, Documents\cm-FeedLab and %APPDATA%\cm-FeedLab are not touched. Silent installs do not ask.
var
  Asked: Boolean;

function Confirm(const D: String): Boolean;
begin
  Result := True;
  if Asked or WizardSilent then
    exit;
  Result := MsgBox(FmtMessage(CustomMessage('AlreadyThere'), [D]), mbConfirmation, MB_YESNO) = IDYES;
  Asked := Result;
end;

function PrevDir(var D: String): Boolean;
var
  K: String;
begin
  K := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{38C267A2-E8A0-4EB4-BDF2-197896FACF35}_is1';
  Result := RegQueryStringValue(HKCU, K, 'InstallLocation', D) or RegQueryStringValue(HKLM, K, 'InstallLocation', D);
  if Result then
  begin
    D := RemoveBackslash(D);
    Result := (D <> '') and DirExists(D);
  end;
end;

// FeedLab already installed: ask right away, before the wizard
function InitializeSetup(): Boolean;
var
  D: String;
begin
  Result := True;
  if PrevDir(D) then
    Result := Confirm(D);
end;

// folder chosen by hand (or a portable copy) that already exists
function NextButtonClick(CurPageID: Integer): Boolean;
var
  D: String;
begin
  Result := True;
  if (CurPageID = wpSelectDir) or (CurPageID = wpReady) then
  begin
    D := RemoveBackslash(WizardDirValue);
    if DirExists(D) then
      Result := Confirm(D);
  end;
end;
