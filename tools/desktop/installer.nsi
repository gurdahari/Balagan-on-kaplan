; Windows installer: for the signed-in user only (no administrator needed), Hebrew and English. Called by build.mjs with SRC, OUT, VER, ICON, LIST, MB
Unicode true
SetCompressor /SOLID lzma
SetCompressorDictSize 64
!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "WinVer.nsh"
!include "x64.nsh"
!define NAME "GTA TEL AVIV"
!define EXE "GTA TEL AVIV.exe"
!define UNKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\GTA TEL AVIV"
Name "${NAME}"
OutFile "${OUT}"
InstallDir "$LOCALAPPDATA\Programs\GTA TEL AVIV"
InstallDirRegKey HKCU "Software\GTA TEL AVIV" "dir"
RequestExecutionLevel user
ManifestDPIAware true
VIProductVersion "${VER}.0"
VIAddVersionKey "ProductName" "${NAME}"
VIAddVersionKey "FileDescription" "${NAME} Setup"
VIAddVersionKey "FileVersion" "${VER}"
VIAddVersionKey "ProductVersion" "${VER}"
VIAddVersionKey "LegalCopyright" "Unofficial fan game"
!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\${EXE}"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Hebrew"
!insertmacro MUI_LANGUAGE "English"
LangString RUNNING ${LANG_HEBREW} "המשחק פתוח. יש לסגור אותו ואז ללחוץ על ניסיון חוזר."
LangString RUNNING ${LANG_ENGLISH} "The game is running. Close it, then press Retry."
LangString OLDWIN ${LANG_HEBREW} "המשחק צריך Windows 10 ומעלה, 64 ביט. אפשר לשחק גם בדפדפן: https://gurdahari.github.io/gta-tel-aviv/"
LangString OLDWIN ${LANG_ENGLISH} "The game needs Windows 10 or newer, 64 bit. It can also be played in the browser: https://gurdahari.github.io/gta-tel-aviv/"
Function .onInit
  ${If} ${RunningX64}
  ${AndIf} ${AtLeastWin10}
    Return
  ${EndIf}
  MessageBox MB_OK|MB_ICONSTOP "$(OLDWIN)" /SD IDOK
  Abort
FunctionEnd
Section "Game"
  again:
  ClearErrors
  Delete "$INSTDIR\${EXE}"
  IfErrors 0 free
  IfFileExists "$INSTDIR\${EXE}" 0 free
  MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "$(RUNNING)" IDRETRY again
  Abort
  free:
  ; an older version first takes its own files away (an old full version left there would be played for ever); saves and the loaded game stay
  ReadRegStr $R0 HKCU "Software\GTA TEL AVIV" "dir"
  StrCmp $R0 "" put
  IfFileExists "$R0\uninstall.exe" 0 put
  ExecWait '"$R0\uninstall.exe" /S /KEEP _?=$R0'
  Delete "$R0\uninstall.exe"
  RMDir "$R0"
  put:
  !define PUT
  !include "${LIST}"
  !undef PUT
  WriteUninstaller "$INSTDIR\uninstall.exe"
  WriteRegStr HKCU "Software\GTA TEL AVIV" "dir" "$INSTDIR"
  CreateShortCut "$SMPROGRAMS\GTA TEL AVIV.lnk" "$INSTDIR\${EXE}"
  CreateShortCut "$DESKTOP\GTA TEL AVIV.lnk" "$INSTDIR\${EXE}"
  WriteRegStr HKCU "${UNKEY}" "DisplayName" "${NAME}"
  WriteRegStr HKCU "${UNKEY}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${UNKEY}" "DisplayIcon" "$INSTDIR\${EXE}"
  WriteRegStr HKCU "${UNKEY}" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegStr HKCU "${UNKEY}" "InstallLocation" "$INSTDIR"
  WriteRegDWORD HKCU "${UNKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNKEY}" "NoRepair" 1
  IntOp $0 ${MB} * 1024
  WriteRegDWORD HKCU "${UNKEY}" "EstimatedSize" $0
SectionEnd
; only what the installer wrote is deleted, folder by folder, and the game files that the program has loaded (load.cjs); saved games stay in %APPDATA%\GTA TEL AVIV
Section "Uninstall"
  !define CUT
  !include "${LIST}"
  !undef CUT
  ${GetParameters} $R0
  ClearErrors
  ${GetOptions} $R0 "/KEEP" $R1
  IfErrors 0 keep
  Delete "$APPDATA\GTA TEL AVIV\game\files\*.*"
  RMDir "$APPDATA\GTA TEL AVIV\game\files"
  Delete "$APPDATA\GTA TEL AVIV\game\now.json"
  Delete "$APPDATA\GTA TEL AVIV\game\now.json.part"
  RMDir "$APPDATA\GTA TEL AVIV\game"
  keep:
  Delete "$INSTDIR\uninstall.exe"
  SetOutPath "$TEMP"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\GTA TEL AVIV.lnk"
  Delete "$DESKTOP\GTA TEL AVIV.lnk"
  DeleteRegKey HKCU "${UNKEY}"
  DeleteRegKey HKCU "Software\GTA TEL AVIV"
SectionEnd
