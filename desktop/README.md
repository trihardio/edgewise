# Mac app, and the Mac and Windows downloads

**Downloads (D-203):** `make desktop-dist` builds `desktop/out/Lemma-mac-<arch>.dmg` on a Mac. The GitHub workflow
`Desktop downloads` (`.github/workflows/desktop.yml`, "Run workflow" with a tag) builds the Mac arm64, Mac x64 and
Windows x64 zips and attaches them to a Release. A download carries the code (`resources/code`, the work tree minus
`scripts/research`), the built UI and uv (`resources/bin`, checksum checked). On its first launch, and after an update,
it copies the code to app data (`Edgewise/code`), installs Python 3.13 and the libraries pinned in
`desktop/constraints.txt` (`make desktop-constraints` re-pins them from `.venv`), then runs uvicorn on :8000. When an API
already answers on :8000, it uses that one. Test hooks: `LEMMA_HOME` (its own code and storage folder) and `LEMMA_PORT`.

**Updates (D-223):** every push to `main` runs `App update` (`.github/workflows/app-update.yml`), which puts the code and the built
UI (about 15 MB) on the release tagged `app-update`. A download checks it at each launch, asks, and opens again on the new
version (`update.js`; `node --test desktop/update.test.js`). `node package.js --update` builds the same archive here. The repo is
public, so the check needs no login; a `gh` login is used when there is one. A change to `main.js`, `update.js` or
Electron reaches people only through a new zip: run `Desktop downloads`.

**The Mac install window (D-230):** the Mac download is a `.dmg` that opens as a window: drag Lemma onto Applications. `install/make.js` draws its ground and the
README's moving picture. After a change to it: run it, photograph `background.svg` at 660x440 in one and two times the size, join both with
`tiffutil -cathidpicheck 1x.png 2x.png -out background.tiff`, and when an icon moved, run `install/window.applescript` on a writable copy and save its `.DS_Store` as `install/DS_Store`.

The rest of this page is the dev build, which runs from this repo folder.


A Mac app with its own window and Dock icon. On every launch it runs `make api` and shows the web UI, so there is no terminal command to remember. It also checks that Claude Code is signed in and offers the sign-in when it is not (D-181).

## First launch: double-click `Lemma.command`

`Lemma.command` sits in the repo folder. Double-click it in Finder after cloning or downloading the repo. It opens Terminal and:

1. asks before installing anything missing: Apple's Command Line Tools, Python 3.11+ (through uv), Claude Code. Node.js 22.12+ gets its download page, because its installer is a macOS package;
2. signs in to Claude (`claude auth login`, a browser page) when Claude Code is not signed in;
3. runs `make setup`, `make ui-setup` + `make ui-build`, `make desktop-setup` + `make desktop-app`, each only when it is missing or older than its code;
4. opens the app.

Run it again after a `git pull`: it rebuilds only what changed. If macOS refuses to open it (a downloaded zip), right-click it and choose Open.

## What the app does on each launch

- **`make api`**: it runs `make api` in the repo folder. When an API already answers on :8000 (`make api-service`, or a VS Code task), `make api` stops at once and the app uses that API; the app then leaves it running when it quits. An API the app started stops when the app quits.
- **Claude login**: it runs `claude auth status`. When Claude Code is missing or not signed in, a dialog offers "Sign in to Claude", which opens `scripts/claude-login.command` in Terminal. The bots and the AI news summary need it; everything else works without it.

Until 2026-12-09 the app ran its own backend on port 47615. The UI keeps plans, drawings and alerts in browser storage per address, so what was saved in the app on :47615 does not show on :8000.

## The commands behind it

Run these in the repo folder.

- `make desktop-setup`: installs the tooling. Needed once (and again if `desktop/node_modules` is deleted).
- `make desktop`: opens the app straight from the code, without building anything. Use it to try changes. The Dock shows a generic icon in this mode.
- `make desktop-app`: builds the real app into `desktop/out/`, for the Mac it runs on (Apple silicon or Intel). The path of the `.app` is printed at the end. Drag it to `/Applications` and keep it in the Dock.

## Rename the app

Edit one line, `name:` under `app:` in `config/settings.yaml`, then run `make desktop-app` again. The new `.app` appears next to the old one in `desktop/out/`. Delete the old one by hand and replace it in `/Applications`.

## After the UI changes

The app shows whatever is in `ui/dist/`. After the UI changes, run `make ui-build`, then quit and reopen the app. No need to rebuild the `.app`. Until the UI has been built, the app shows a "not built yet" page.

## Limitation

The app does not contain the code. It runs `make api` in this repo folder, the place where it was built. If you move or delete the folder, the app stops working until you double-click `Lemma.command` (or run `make desktop-app`) in the new place.

## Changing the icon

Edit `desktop/icon/icon.svg`, run `bash desktop/icon/build-icon.sh` (needs Google Chrome), then `make desktop-app`.
