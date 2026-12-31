# Versions for Windows and Mac

Files: `tools/desktop/` (`main.cjs` = the program around the game, `installer.nsi` = Windows installer, `build.mjs` = makes everything, `icon.svg` + `icon.mjs`).

## Make them
```
tools/publish/stage.sh <empty folder>                                     # the finished game without developer pages
node tools/desktop/build.mjs <that folder> <work folder> 0.1.0 win,mac-arm64,mac-x64
```
Result in `<work folder>/dist`: `GTA-TEL-AVIV-<version>-windows.exe` (installer), `…-mac-arm64.zip` (M1 and newer), `…-mac-x64.zip` (Intel). About 160 to 185 MB each and 12 minutes on 4 cores, nearly all of it packing. `linux` as a target gives a folder for a test on this machine.

## How it works
- Electron 45.8.3 shows the same files as the web version through its own address `app://game`; no network at all, page in a sandbox, no developer tools. F11 or Alt+Enter = full screen. Saves lie in the user's own program data.
- Windows: installs for one user without administrator rights, Hebrew and English, start menu + desktop, uninstaller removes only its own files and leaves the saves.
- Mac: one zip per processor, signed "ad hoc" by `rcodesign` (needed so that it starts at all on Apple processors).
- `GTA_TEST=<file.png>` starts the game by itself, takes a picture and ends (used for the Linux folder).

## Not done
- **No certificates**, so Windows shows "Windows protected your PC" (More info → Run anyway) and the Mac refuses the first start (System settings → Privacy & security → Open anyway). A Windows certificate and an Apple developer account cost money every year: the owner decides.
- **Never started on a real Windows or Mac.** Only the Linux folder was started here (software drawing, whole game up to the first screen, no errors).
- No updates by itself: a new version is a new installer.
