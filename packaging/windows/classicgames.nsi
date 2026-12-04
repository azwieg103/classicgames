; Zwiegnet Classic Games installer. Creates a Start Menu shortcut per game.
Unicode true
Name "Zwiegnet Classic Games"
OutFile "..\..\dist\classicgames-setup.exe"
InstallDir "$PROGRAMFILES64\Zwiegnet\Classic Games"
InstallDirRegKey HKCU "Software\Zwiegnet\ClassicGames" "InstallDir"
RequestExecutionLevel admin
ShowInstDetails show

!include "MUI2.nsh"

!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Install"
  SetOutPath $INSTDIR
  File "..\..\dist\win\classicgames.exe"
  File "..\..\dist\win\minesweeper.exe"
  File "..\..\dist\win\solitaire.exe"
  File "..\..\dist\win\pinball.exe"
  File "..\..\dist\win\rodent.exe"
  File "..\..\dist\win\oz.exe"
  File "..\..\dist\win\westward.exe"
  File "..\..\README.md"
  File "..\..\LICENSE"

  CreateDirectory "$SMPROGRAMS\Zwiegnet Classic Games"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Zwiegnet Classic Games.lnk" "$INSTDIR\classicgames.exe"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Minesweeper.lnk" "$INSTDIR\minesweeper.exe"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Solitaire.lnk" "$INSTDIR\solitaire.exe"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Cadet Pinball.lnk" "$INSTDIR\pinball.exe"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Rodent's Revenge.lnk" "$INSTDIR\rodent.exe"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Reading Adventures Oz.lnk" "$INSTDIR\oz.exe"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Westward Trail.lnk" "$INSTDIR\westward.exe"
  CreateShortcut "$SMPROGRAMS\Zwiegnet Classic Games\Uninstall.lnk" "$INSTDIR\Uninstall.exe"

  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Zwiegnet\ClassicGames" "InstallDir" "$INSTDIR"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\ZwiegnetClassicGames" "DisplayName" "Zwiegnet Classic Games"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\ZwiegnetClassicGames" "UninstallString" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\ZwiegnetClassicGames" "Publisher" "Zwiegnet"
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Zwiegnet Classic Games.lnk"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Minesweeper.lnk"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Solitaire.lnk"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Cadet Pinball.lnk"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Rodent's Revenge.lnk"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Reading Adventures Oz.lnk"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Westward Trail.lnk"
  Delete "$SMPROGRAMS\Zwiegnet Classic Games\Uninstall.lnk"
  RMDir "$SMPROGRAMS\Zwiegnet Classic Games"
  Delete "$INSTDIR\classicgames.exe"
  Delete "$INSTDIR\minesweeper.exe"
  Delete "$INSTDIR\solitaire.exe"
  Delete "$INSTDIR\pinball.exe"
  Delete "$INSTDIR\rodent.exe"
  Delete "$INSTDIR\oz.exe"
  Delete "$INSTDIR\westward.exe"
  Delete "$INSTDIR\README.md"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Zwiegnet\ClassicGames"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\ZwiegnetClassicGames"
SectionEnd
