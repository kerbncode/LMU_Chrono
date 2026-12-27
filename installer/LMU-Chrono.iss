; Installateur de LMU Chrono (Inno Setup 6) : fabrique dist\LMU-Chrono-Setup.exe à partir de dist\LMU-Chrono.exe,
; qui doit déjà exister (build_exe.bat). Le numéro de version est donné par la ligne de commande :
;   ISCC.exe /DAppVersion=1.2.0 installer\LMU-Chrono.iss
; (le workflow de release le tire de l'étiquette ; « dev » si l'option est absente).
; Installation par utilisateur, sans droits d'administrateur : %LOCALAPPDATA%\Programs\LMU Chrono.
; L'assistant suit la langue de Windows (français ou anglais), sans texte propre à ajouter ici.

#define AppName "LMU Chrono"
#define AppExe "LMU-Chrono.exe"
#ifndef AppVersion
  #define AppVersion "dev"
#endif

[Setup]
; Identifiant fixe : une nouvelle version s'installe par-dessus l'ancienne au lieu d'en créer une seconde
AppId={{8F3C2A56-4B1D-4E7A-9C52-6D0E7B1A3F94}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Kerb&Code
AppPublisherURL=https://github.com/kerbncode/LMU_Chrono
AppSupportURL=https://github.com/kerbncode/LMU_Chrono/issues
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=..\lmu_dashboard\resources\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
OutputDir=..\dist
OutputBaseFilename=LMU-Chrono-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; La fermeture automatique d'Inno Setup ne sait fermer que les programmes à fenêtre : LMU Chrono n'a que son icône
; près de l'horloge. Il est arrêté par PrepareToInstall (section [Code]) avant de remplacer son exécutable.
CloseApplications=no
ShowLanguageDialog=auto
LanguageDetectionMethod=uilanguage

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
; Mise à jour en un clic depuis la page (installation silencieuse) : LMU Chrono se rouvre tout seul
Filename: "{app}\{#AppExe}"; Flags: nowait; Check: WizardSilent

[UninstallRun]
; Le programme ne peut pas être supprimé pendant qu'il tourne
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM {#AppExe}"; Flags: runhidden; RunOnceId: "StopApp"

[UninstallDelete]
; Données de l'utilisateur (base, réglages, journal, fichiers extraits du jeu), comme la désinstallation de la page
Type: filesandordirs; Name: "{localappdata}\{#AppName}"

[Code]
// Arrête LMU Chrono s'il tourne (mise à jour par-dessus une version lancée), puis laisse un instant à Windows pour
// libérer le fichier. /T arrête aussi son processus enfant (l'exécutable autonome en lance un).
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ResultCode: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /T /IM {#AppExe}', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(800);
  Result := '';
end;
