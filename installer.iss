; Inno Setup script for Convert to MD. Build with:  ISCC /DAppVersion=1.1.0 installer.iss
; (release.ps1 does this for you.)
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
; Fixed AppId so every new installer upgrades the existing install in place.
AppId={{6F1D5C52-3B7A-4C0E-9B38-2D8E7A1C4F10}
AppName=Convert to MD
AppVersion={#AppVersion}
AppPublisher=sabarinaths17
DefaultDirName={localappdata}\Programs\ConvertToMD
DefaultGroupName=Convert to MD
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\Convert to MD.exe
SetupIconFile=icon.ico
OutputDir=installer
OutputBaseFilename=ConvertToMD-Setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Shortcuts:"

[Files]
Source: "dist\Convert to MD.exe"; DestDir: "{app}"; Flags: ignoreversion

[InstallDelete]
; files and shortcuts left over from the old "ConvertToMD" name
Type: files; Name: "{app}\ConvertToMD.exe"
Type: files; Name: "{autoprograms}\ConvertToMD.lnk"
Type: files; Name: "{autodesktop}\ConvertToMD.lnk"

[Icons]
Name: "{autoprograms}\Convert to MD"; Filename: "{app}\Convert to MD.exe"
Name: "{autodesktop}\Convert to MD"; Filename: "{app}\Convert to MD.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Convert to MD.exe"; Description: "Launch Convert to MD"; Flags: nowait postinstall skipifsilent
