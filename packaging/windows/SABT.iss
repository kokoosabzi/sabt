#ifndef AppVersion
  #define AppVersion "0.1.0"
#endif
[Setup]
AppId={{8A0D1D8A-5A9A-4C5A-9D8B-7C1A1B3C9D20}
AppName=SABT
AppVersion={#AppVersion}
AppVerName=SABT {#AppVersion}
AppPublisher=SABT
DefaultDirName={localappdata}\Programs\SABT
DefaultGroupName=SABT
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
MinVersion=10.0
OutputDir=..\..\dist-installer
OutputBaseFilename=SABT-Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=SABT
UninstallDisplayIcon={app}\SABT.exe
SetupLogging=yes
CloseApplications=yes
RestartApplications=no
VersionInfoVersion={#AppVersion}.0
VersionInfoProductName=SABT
VersionInfoDescription=SABT Windows installer
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked
[Files]
Source: "..\..\dist\SABT\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\SABT"; Filename: "{app}\SABT.exe"; Parameters: "start"; WorkingDir: "{app}"
Name: "{group}\Create initial administrator"; Filename: "{cmd}"; Parameters: "/k ""{app}\SABT.exe"" bootstrap"; WorkingDir: "{app}"
Name: "{group}\Stop SABT"; Filename: "{app}\SABT.exe"; Parameters: "stop"; WorkingDir: "{app}"
Name: "{group}\Create database backup"; Filename: "{cmd}"; Parameters: "/k ""{app}\SABT.exe"" backup create"; WorkingDir: "{app}"
Name: "{autodesktop}\SABT"; Filename: "{app}\SABT.exe"; Parameters: "start"; WorkingDir: "{app}"; Tasks: desktopicon
[Run]
Filename: "{app}\SABT.exe"; Parameters: "setup"; WorkingDir: "{app}"; Flags: runhidden waituntilterminated; StatusMsg: "Preparing SABT local database..."
[UninstallDelete]
; Deliberately do not delete %LOCALAPPDATA%\SABT. User data and backups survive uninstall.
