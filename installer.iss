[Setup]
AppName=Study Bots
AppVersion=1.0
DefaultDirName={localappdata}\Programs\StudyBots
PrivilegesRequired=lowest
OutputDir=installer_out
OutputBaseFilename=StudyBots-Setup
SetupIconFile=icon.ico
ArchitecturesInstallIn64BitMode=x64compatible

[Files]
Source: "dist\StudyBots\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Study Bots"; Filename: "{app}\StudyBots.exe"
Name: "{autodesktop}\Study Bots"; Filename: "{app}\StudyBots.exe"

[Run]
Filename: "{app}\StudyBots.exe"; Parameters: "--setup"; StatusMsg: "Downloading Chrome..."; Flags: runhidden waituntilterminated
Filename: "{app}\StudyBots.exe"; Description: "Start Study Bots"; Flags: nowait postinstall skipifsilent
