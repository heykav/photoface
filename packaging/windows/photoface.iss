; Inno Setup script: turns PyInstaller's dist\photoface\ folder into a
; per-user Windows installer (no admin rights needed).
;   iscc /DAppVersion=1.2.3 packaging\windows\photoface.iss
; Output: dist\photoface-Windows-setup.exe (unsigned; see docs/SIGNING.md)

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{6B1E4C2A-9F3D-4E57-A8C1-5D2F7E9B0A14}
AppName=photoface
AppVersion={#AppVersion}
AppPublisher=Krishna Anubhav
AppPublisherURL=https://github.com/heykav/photoface
DefaultDirName={localappdata}\Programs\photoface
DefaultGroupName=photoface
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\..\dist
OutputBaseFilename=photoface-Windows-setup
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\..\LICENSE
UninstallDisplayIcon={app}\photoface.exe

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\..\dist\photoface\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\photoface"; Filename: "{app}\photoface.exe"
Name: "{group}\Uninstall photoface"; Filename: "{uninstallexe}"
Name: "{autodesktop}\photoface"; Filename: "{app}\photoface.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\photoface.exe"; Description: "{cm:LaunchProgram,photoface}"; Flags: nowait postinstall skipifsilent

; Uninstalling removes the program only. Your library database, thumbnails
; and settings in %USERPROFILE%\.photoface are left alone (delete that
; folder yourself to erase them); your photos are never touched.
