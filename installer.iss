; Inno Setup script for ConvertToMD. Build with:  ISCC /DAppVersion=1.1.0 installer.iss
; (release.ps1 does this for you.)
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
; Fixed AppId so every new installer upgrades the existing install in place.
AppId={{6F1D5C52-3B7A-4C0E-9B38-2D8E7A1C4F10}
AppName=ConvertToMD
AppVersion={#AppVersion}
AppPublisher=sabarinaths17
DefaultDirName={localappdata}\Programs\ConvertToMD
DefaultGroupName=ConvertToMD
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\ConvertToMD.exe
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
Source: "dist\ConvertToMD.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\ConvertToMD"; Filename: "{app}\ConvertToMD.exe"
Name: "{autodesktop}\ConvertToMD"; Filename: "{app}\ConvertToMD.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ConvertToMD.exe"; Description: "Launch ConvertToMD"; Flags: nowait postinstall skipifsilent
