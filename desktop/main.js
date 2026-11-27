// Electron main process: starts the local backend, shows its web UI in one window.
const { app, BrowserWindow, Menu, dialog, screen, shell } = require('electron');
const { spawn, execFile } = require('child_process');
const fs = require('fs');
const http = require('http');
const net = require('net');
const path = require('path');
const readName = require('./app-name');

const HEALTH_TIMEOUT_MS = 40000;

// Unpackaged: repo is the parent of desktop/. Packaged: package.js wrote the path (and name) at build time.
const baked = app.isPackaged ? require(path.join(process.resourcesPath, 'repo-root.json')) : null;
const repoRoot = baked ? baked.repoRoot : path.resolve(__dirname, '..');
const appName = baked ? baked.name : readName(repoRoot);
app.setName(appName);
// Saved UI state (plans, watchlist, window size) sits in the folder made under the app's first name.
// Keep using it, so renaming the app does not start from empty storage.
app.setPath('userData', path.join(app.getPath('appData'), 'Edgewise'));

let child = null;
let stderrTail = '';
let win = null;
let stopping = false;

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) app.quit();
app.on('second-instance', () => {
  if (!win) return;
  if (win.isMinimized()) win.restore();
  win.focus();
});

// The UI keeps plans, equity and watchlist additions in browser storage, which is tied to the
// origin (host + port). So the app asks for the same port every launch and only falls back to a
// random one when that port is taken; in that run the saved state is not visible.
const HOME_PORT = 47615;

function listenOn(port) {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.once('error', reject);
    srv.listen(port, '127.0.0.1', () => {
      const { port: got } = srv.address();
      srv.close(() => resolve(got));
    });
  });
}

function freePort() {
  return listenOn(HOME_PORT).catch(() => listenOn(0));
}

// Finder launches get a minimal PATH; the backend needs the user's (for the `claude` CLI).
function loginShellPath() {
  return new Promise((resolve) => {
    execFile(process.env.SHELL || '/bin/zsh', ['-ilc', 'echo -n "$PATH"'], { timeout: 5000 }, (err, out) => {
      const p = err ? '' : out.split('\n').pop().trim();
      resolve(p || process.env.PATH || '/usr/bin:/bin');
    });
  });
}

function healthy(port) {
  return new Promise((resolve) => {
    const req = http.get({ host: '127.0.0.1', port, path: '/health', timeout: 1000 }, (res) => {
      res.resume();
      resolve(res.statusCode === 200);
    });
    req.on('error', () => resolve(false));
    req.on('timeout', () => { req.destroy(); resolve(false); });
  });
}

async function waitForBackend(port) {
  const deadline = Date.now() + HEALTH_TIMEOUT_MS;
  while (Date.now() < deadline) {
    if (child.exitCode !== null || child.signalCode) return 'exited';
    if (await healthy(port)) return 'ok';
    await new Promise((r) => setTimeout(r, 250));
  }
  return 'timeout';
}

async function fail(message, detail) {
  console.error(`${message}\n${detail}`);
  await stopBackend(); // the dialog blocks signal handling, so nothing may be left running behind it
  await dialog.showMessageBox({ type: 'error', buttons: ['Quit'], message, detail });
  app.quit();
}

function stopBackend() {
  return new Promise((resolve) => {
    if (!child || child.exitCode !== null || child.signalCode) return resolve();
    const signal = (s) => { try { process.kill(-child.pid, s); } catch { /* group already gone */ } };
    child.once('exit', resolve);
    signal('SIGTERM');
    setTimeout(() => signal('SIGKILL'), 3000).unref();
  });
}

// shortcut: waits for will-quit to stop the backend, so a hard-killed app (SIGKILL) can leave one behind.
app.on('will-quit', (e) => {
  if (stopping) return;
  stopping = true;
  e.preventDefault();
  stopBackend().then(() => app.quit());
});
process.on('SIGTERM', () => app.quit());
process.on('SIGINT', () => app.quit());
app.on('window-all-closed', () => app.quit());

function loadBounds() {
  try {
    const b = JSON.parse(fs.readFileSync(path.join(app.getPath('userData'), 'window-state.json'), 'utf8'));
    const onScreen = screen.getAllDisplays().some(({ workArea: a }) =>
      b.x >= a.x && b.y >= a.y && b.x < a.x + a.width - 100 && b.y < a.y + a.height - 100);
    return { width: b.width, height: b.height, ...(onScreen ? { x: b.x, y: b.y } : {}) };
  } catch {
    return {};
  }
}

function saveBounds() {
  try {
    fs.mkdirSync(app.getPath('userData'), { recursive: true });
    fs.writeFileSync(path.join(app.getPath('userData'), 'window-state.json'), JSON.stringify(win.getNormalBounds()));
  } catch { /* losing the window position is harmless */ }
}

function openWindow(port) {
  const uiBuilt = fs.existsSync(path.join(repoRoot, 'ui', 'dist', 'index.html'));
  const target = uiBuilt ? `http://127.0.0.1:${port}/` : null;
  const origin = target ? new URL(target).origin : 'null'; // file:// pages have origin "null"

  win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 1100, minHeight: 700,
    ...loadBounds(),
    backgroundColor: '#070b15', // DESIGN.md bg, so opening shows no flash of another colour
    show: false,
    titleBarStyle: 'hiddenInset',
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true },
  });
  win.once('ready-to-show', () => win.show());
  win.on('close', saveBounds);
  win.on('closed', () => { win = null; });

  const toBrowser = (url) => { if (/^https?:/.test(url)) shell.openExternal(url); };
  win.webContents.setWindowOpenHandler(({ url }) => { toBrowser(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => {
    if (new URL(url).origin === origin) return;
    e.preventDefault();
    toBrowser(url);
  });

  if (target) win.loadURL(target);
  else win.loadFile(path.join(__dirname, 'missing-ui.html'));
}

async function start() {
  const python = process.env.DESKTOP_PYTHON || path.join(repoRoot, '.venv', 'bin', 'python');
  const cmd = `  cd "${repoRoot}"\n  make setup`;
  const fix = `Open Terminal and run:\n\n${cmd}`;
  if (!fs.existsSync(python)) {
    return fail('The backend is not installed yet.', `Python was not found at:\n${python}\n\n${fix}`);
  }

  const port = await freePort();
  const PATH = await loginShellPath();
  child = spawn(python, ['-m', 'uvicorn', 'edgewise.api.app:app', '--host', '127.0.0.1', '--port', String(port)], {
    cwd: repoRoot,
    env: { ...process.env, PATH, PYTHONPATH: path.join(repoRoot, 'src') },
    detached: true, // own process group, so the whole tree can be killed on quit
    stdio: ['ignore', 'ignore', 'pipe'],
  });
  child.stderr.on('data', (d) => { stderrTail = (stderrTail + d).slice(-1500); });
  child.on('error', (err) => { stderrTail += `\n${err.message}`; });
  const closed = new Promise((resolve) => child.once('close', resolve)); // stdio fully drained

  const state = await waitForBackend(port);
  if (state === 'exited') {
    await Promise.race([closed, new Promise((r) => setTimeout(r, 1000))]);
    const how = child.signalCode ? `It was stopped by signal ${child.signalCode}.` : `It exited with code ${child.exitCode}.`;
    const output = stderrTail.trim();
    const detail = child.signalCode && !output
      ? `${how}\n\nIt printed nothing, so it was stopped from outside, most likely by another copy of the app or a test quitting. Reopening the app should work.\n\nIf it keeps happening, open Terminal and run:\n\n${cmd}`
      : `${how}\n\nLast backend output:\n${output || '(nothing)'}\n\n${fix}`;
    return fail('The backend stopped right after starting.', detail);
  }
  if (state === 'timeout') {
    return fail(`The backend did not answer within ${HEALTH_TIMEOUT_MS / 1000} seconds.`, `Last backend output:\n${stderrTail.trim() || '(nothing)'}\n\n${fix}`);
  }
  openWindow(port);
}

app.whenReady().then(() => {
  if (!gotLock) return; // a second launch only focuses the first one
  // Spelled out instead of role 'appMenu': that one adds Hide Others on ⌥⌘H, which macOS takes
  // before the page sees it, and the chart uses ⌥⌘H for TradingView's "Hide all drawings".
  const appSubmenu = {
    label: app.name,
    submenu: [
      { role: 'about' }, { type: 'separator' },
      { role: 'hide' }, { role: 'unhide' }, { type: 'separator' },
      { role: 'quit' },
    ],
  };
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    appSubmenu, { role: 'editMenu' }, { role: 'viewMenu' }, { role: 'windowMenu' },
  ]));
  return start();
});
