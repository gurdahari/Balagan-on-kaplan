# Programs for Windows and Mac

Since 31 Dec 2026 there are two kinds. **Small (`lite`, what people download):** only the program, it loads the game from the open site https://gurdahari.github.io/gta-tel-aviv/ at the first start (about 140 MB), afterwards it runs without internet and renews itself. **Full:** the game inside, never asks the network. Both have the same `main.cjs`; a folder `game` beside it makes the difference.

Files in `tools/desktop/`: `main.cjs` the program around the game, `load.cjs` loads, checks and renews the game files, `load/index.html` the page of the first start, `installer.nsi` the Windows installer, `build.mjs` makes everything, `site.mjs` + `test.mjs` the proof, `icon.svg` + `icon.mjs`. And `tools/publish/files.py`: the list `files.json` for the site.

## Publish a new version of the game
`tools/publish/files.py <finished page>` as the last step before the push to the site (site.sh does it). That is all: every program finds the new `files.json` at its next start and loads what has changed. New programs are only needed when something in `tools/desktop/` or Electron changes.

## Make the programs
```
node tools/desktop/build.mjs lite <work folder> 0.3.0 win,mac-arm64,mac-x64       # small ones: GTA-TEL-AVIV-Windows.exe, -Mac-Apple.dmg, -Mac-Intel.dmg
node tools/desktop/build.mjs <folder of stage.sh> <work folder> 0.3.0 win         # a full one
```
Result in `<work folder>/dist`. What the work folder must hold (Electron, packager, rcodesign, icon, libdmg-hfsplus) is written at the top of `build.mjs`. @TIMES@ `linux` as a target gives a folder for tests on this machine.

They lie in the repository gurdahari/gta-tel-aviv on their own branch `downloads` (one file may have 100 MiB there), links in the README of the site (`tools/publish/site/README.md`).

## How the game is loaded and renewed
- `files.json` = `{ v:1, version:"<UTC time>", bytes, files:{ path:[size, sha256] } }`. Nothing in it is trusted: strange paths, sizes or hashes are refused.
- On the computer: `<user data>/game/files/<sha256>` and `now.json` (the installed list). A file is kept under its hash, so two versions can never mix and an unchanged file is there only once. Written as `.part`, checked (size and sha256), then renamed.
- First start: twelve files at a time, bar with megabytes. After a break it goes on where it stopped, also inside a file and after closing the program; tries again every ten seconds by itself or with the button.
- Later starts: the installed version starts at once; 20 seconds later the program looks at the site, loads what is new beside it (two files at a time) and uses it from the next start. Then files that neither version needs are deleted.
- GitHub gives old answers for up to ten minutes after a push and ignores `?query`. A file that does not fit its hash is not used; the program says so and tries again until everything fits.
- A file that the disk has spoiled is noticed when the game asks for it and loaded again.
- Only the main process may use the network, and only that one address: own session, own rule, no cookies, the same `User-Agent` for everybody. The page of the game has no network and no Node. `GTA_SITE=<address>` replaces the site for tests, and then the program writes what it does (`[gta] …`).

## The rest
- Electron 45.8.3, address `app://game`, page in a sandbox. F11 or Alt+Enter = full screen. Saves lie in the user's own program data and stay when the program is renewed or removed.
- Windows: for one user without administrator rights, Hebrew and English. A new version first takes away the files of the old one (an old full version left there would be played for ever). The uninstaller also deletes the loaded game, not the saves.
- Mac: disk image (HFS+, LZMA, made with the same tool and settings as Firefox) with the program and a link to Applications; signed "ad hoc" by `rcodesign` after the languages were taken out. Needs macOS 13, as this Electron does.
- Of Chromium's languages he, en, ar, ru, fr, es are left. Its licences lie beside the program (Windows) and in `Contents/Resources` (Mac).
- `GTA_TEST=<file.png>` starts the game by itself, takes a picture and ends.

## Proof
`node tools/desktop/test.mjs <empty folder> [game folder]`: @TESTS@
