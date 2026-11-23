# Mac app

A Mac app with its own window and Dock icon. It starts the backend by itself and shows the web UI, so there is no terminal command to remember.

## The three commands

Run these in the repo folder.

- `make desktop-setup`: installs the tooling. Needed once (and again if `desktop/node_modules` is deleted).
- `make desktop`: opens the app straight from the code, without building anything. Use it to try changes. The Dock shows a generic icon in this mode.
- `make desktop-app`: builds the real app into `desktop/out/`. The path of the `.app` is printed at the end. Drag it to `/Applications` and keep it in the Dock.

The backend needs the Python environment from `make setup`. If it is missing, the app says so and tells you what to run.

## Rename the app

Edit one line, `name:` under `app:` in `config/settings.yaml`, then run `make desktop-app` again. The new `.app` appears next to the old one in `desktop/out/`. Delete the old one by hand and replace it in `/Applications`.

## After the UI changes

The app shows whatever is in `ui/dist/`. After the UI changes, run `make ui-build`, then quit and reopen the app. No need to rebuild the `.app`. Until the UI has been built, the app shows a "not built yet" page.

## Limitation

The app does not contain the code. It runs the backend from this repo folder, from the place where it was built. If you move or delete the folder, the app stops working until you run `make desktop-app` again from the new place.

## Changing the icon

Edit `desktop/icon/icon.svg`, run `bash desktop/icon/build-icon.sh` (needs Google Chrome), then `make desktop-app`.
