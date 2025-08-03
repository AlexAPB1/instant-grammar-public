; Inno Setup Script for Instant Grammar
; Creates a professional Windows installer

#define MyAppName "Instant Grammar"
#define MyAppVersion "1.0.1"
#define MyAppPublisher "Instant Grammar Team"
#define MyAppURL "https://github.com/yourusername/instant_grammar"
#define MyAppExeName "InstantGrammar.exe"
#define MyAppDescription "AI-powered text rewriting tool for Windows"

[Setup]
; NOTE: The value of AppId uniquely identifies this application.
AppId={{B8E4A5F2-7C9D-4E3A-8F1B-2D6C9E4A7B5F}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=
InfoBeforeFile=
InfoAfterFile=
OutputDir=installer_output
OutputBaseFilename=InstantGrammar_Setup_v{#MyAppVersion}
SetupIconFile=app_icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64 arm64
ArchitecturesInstallIn64BitMode=x64 arm64
; Smart installation settings
UsePreviousAppDir=yes
UsePreviousGroup=yes
UsePreviousSetupType=yes
UsePreviousTasks=yes
; Uninstaller settings
UninstallDisplayName={#MyAppName} {#MyAppVersion}
UninstallDisplayIcon={app}\{#MyAppExeName}
CreateUninstallRegKey=yes
ShowUndisplayableLanguages=no
; Version and upgrade handling
VersionInfoVersion={#MyAppVersion}
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppDescription}
VersionInfoCopyright=Copyright © 2025 {#MyAppPublisher}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
; Install the correct executable based on architecture
Source: "dist\x64\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion; Check: Is64BitInstallMode and not IsARM64
Source: "dist\arm64\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion; Check: IsARM64
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
; NOTE: Don't use "Flags: ignoreversion" on any shared system files

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "{#MyAppDescription}"
Name: "{group}\{cm:ProgramOnTheWeb,{#MyAppName}}"; Filename: "{#MyAppURL}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "{#MyAppDescription}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: quicklaunchicon

[Registry]
Root: HKCU; Subkey: "Software\{#MyAppName}"; Flags: uninsdeletekeyifempty
Root: HKCU; Subkey: "Software\{#MyAppName}\Settings"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Clean up log files and user data
Type: filesandordirs; Name: "{app}\*.log"
Type: filesandordirs; Name: "{app}\config.ini"
Type: filesandordirs; Name: "{app}\cache"
Type: filesandordirs; Name: "{userappdata}\InstantGrammar\*.log"

[UninstallRun]
; Stop any running instances before uninstall
Filename: "taskkill"; Parameters: "/f /im InstantGrammar.exe"; Flags: runhidden; RunOnceId: "StopInstantGrammar"

[Code]
// Define functions first (before they are used)
function IsARM64: Boolean;
begin
  Result := (ProcessorArchitecture = paARM64);
end;

function GetArchName: String;
begin
  if IsARM64 then
    Result := 'ARM64'
  else
    Result := 'x64';
end;

// Get currently installed version
function GetInstalledVersion(): String;
begin
  Result := '';
  if not RegQueryStringValue(HKEY_CURRENT_USER, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{B8E4A5F2-7C9D-4E3A-8F1B-2D6C9E4A7B5F}_is1', 'DisplayVersion', Result) then
    RegQueryStringValue(HKEY_LOCAL_MACHINE, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{B8E4A5F2-7C9D-4E3A-8F1B-2D6C9E4A7B5F}_is1', 'DisplayVersion', Result);
end;

// Check if Instant Grammar is currently running
function IsInstantGrammarRunning(): Boolean;
var
  WbemLocator: Variant;
  WMIService: Variant;
  WbemObjectSet: Variant;
begin
  Result := False;
  try
    WbemLocator := CreateOleObject('WbemScripting.SWbemLocator');
    WMIService := WbemLocator.ConnectServer('', 'root\CIMV2', '', '');
    WbemObjectSet := WMIService.ExecQuery('SELECT * FROM Win32_Process WHERE Name="InstantGrammar.exe"');
    Result := (WbemObjectSet.Count > 0);
  except
    // If WMI fails, fall back to simpler check
    Result := False;
  end;
end;

// Check if this is an upgrade installation
function IsUpgrade(): Boolean;
var
  InstalledVersion: String;
begin
  InstalledVersion := GetInstalledVersion();
  Result := (InstalledVersion <> '') and (InstalledVersion <> '{#MyAppVersion}');
end;

procedure InitializeWizard();
var
  WelcomeText: String;
  InstalledVersion: String;
begin
  InstalledVersion := GetInstalledVersion();
  
  if InstalledVersion <> '' then begin
    // This is an upgrade or repair
    if InstalledVersion = '{#MyAppVersion}' then begin
      WizardForm.WelcomeLabel1.Caption := 'Repair Instant Grammar';
      WelcomeText := 'This will repair your existing Instant Grammar installation.';
    end else begin
      WizardForm.WelcomeLabel1.Caption := 'Upgrade Instant Grammar';
      WelcomeText := 'This will upgrade Instant Grammar from version ' + InstalledVersion + ' to {#MyAppVersion}.';
    end;
  end else begin
    // Fresh installation
    WizardForm.WelcomeLabel1.Caption := 'Welcome to Instant Grammar Setup';
    WelcomeText := 'This will install Instant Grammar, an AI-powered text rewriting tool that works in any Windows application.' + #13#13 + 
      'Key Features:' + #13 +
      '• Highlight text in any app and press Ctrl+Shift+R' + #13 +
      '• Automatically fixes grammar and typos using AI' + #13 +
      '• Works in Word, browsers, email, and more' + #13 +
      '• Requires OpenAI API key (paid service)' + #13 +
      '• Supports both x64 and ARM64 Windows PCs';
  end;
  
  WizardForm.WelcomeLabel2.Caption := WelcomeText + #13#13 +
    'Installing for: ' + GetArchName + ' architecture' + #13#13 +
    'Click Next to continue, or Cancel to exit Setup.';
end;



// Main setup initialization
function InitializeSetup(): Boolean;
var
  InstalledVersion: String;
  MsgText: String;
  MsgResult: Integer;
begin
  Result := True;
  
  // Check if InstantGrammar is running
  if IsInstantGrammarRunning() then begin
    MsgText := 'Instant Grammar is currently running.' + #13#13 +
              'Please close the application before continuing with the installation.' + #13#13 +
              'Click OK to close InstantGrammar automatically, or Cancel to exit setup.';
    MsgResult := MsgBox(MsgText, mbConfirmation, MB_OKCANCEL);
    
    if MsgResult = IDOK then begin
      // Try to close the application gracefully
      Exec('taskkill', '/f /im InstantGrammar.exe', '', SW_HIDE, ewWaitUntilTerminated, MsgResult);
      Sleep(1000); // Wait a bit for the process to close
      
      // Check again if it's still running
      if IsInstantGrammarRunning() then begin
        MsgBox('Unable to close Instant Grammar automatically.' + #13#13 +
               'Please close it manually and run the installer again.', mbError, MB_OK);
        Result := False;
      end;
    end else begin
      Result := False; // User cancelled
    end;
  end;
  
  // Show upgrade/installation message
  if Result then begin
    InstalledVersion := GetInstalledVersion();
    if InstalledVersion <> '' then begin
      if InstalledVersion = '{#MyAppVersion}' then begin
        MsgText := 'Instant Grammar {#MyAppVersion} is already installed.' + #13#13 +
                   'Would you like to repair the installation?';
        MsgResult := MsgBox(MsgText, mbConfirmation, MB_YESNO);
        if MsgResult = IDNO then
          Result := False;
      end else begin
        MsgText := 'Instant Grammar ' + InstalledVersion + ' is currently installed.' + #13#13 +
                   'This will upgrade to version {#MyAppVersion}.' + #13#13 +
                   'Continue with the upgrade?';
        MsgResult := MsgBox(MsgText, mbConfirmation, MB_YESNO);
        if MsgResult = IDNO then
          Result := False;
      end;
    end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then begin
    // Create application data directory if needed
    CreateDir(ExpandConstant('{userappdata}\InstantGrammar'));
  end;
end;