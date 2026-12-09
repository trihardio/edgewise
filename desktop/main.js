// Electron main process: runs `make api` (D-181), shows its web UI in one window, checks the Claude login.
const { app, BrowserWindow, Menu, dialog, screen, shell } = require('electron');
const { spawn, execFile } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');
const readName = require('./app-name');
const claudeStatus = require('./claude-login');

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

// `make api` serves on :8000 and exits at once when an API already answers there (the launchd agent of D-158, or a
// VS Code task), so the app and a browser tab share one backend. The UI's saved state (plans, drawings, alerts) lives in
// browser storage per origin: the app's own state from :47615 (before D-181) does not show on :8000.
const API_PORT = 8000;

// Finder launches get a minimal PATH; `make api` and the `claude` CLI need the user's. ~/.local/bin is where
// Anthropic's installer puts `claude` (Lemma.command may have just installed it).
function loginShellPath() {
  return new Promise((resolve) => {
    execFile(process.env.SHELL || '/bin/zsh', ['-ilc', 'echo -n "$PATH"'], { timeout: 5000 }, (err, out) => {
      const p = (err ? '' : out.split('\n').pop().trim()) || process.env.PATH || '/usr/bin:/bin';
      resolve(`${p}:${path.join(app.getPath('home'), '.local', 'bin')}`);
    });
  });
}

// Lemma.command (or the login part of it) in a Terminal window: it asks before installing anything.
function openInTerminal(file) {
  execFile('open', ['-a', 'Terminal', file], (err) => {
    if (err) dialog.showErrorBox('Terminal did not open.', `Open this file by hand:\n${file}\n\n${err.message}`);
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

// Exit code 0 means `make api` found an API already answering (it may be slow to answer this check), so keep asking.
async function waitForBackend() {
  const deadline = Date.now() + HEALTH_TIMEOUT_MS;
  while (Date.now() < deadline) {
    if (await healthy(API_PORT)) return 'ok';
    if (child.signalCode || (child.exitCode !== null && child.exitCode !== 0)) return 'exited';
    await new Promise((r) => setTimeout(r, 250));
  }
  return 'timeout';
}

async function fail(message, detail) {
  console.error(`${message}\n${detail}`);
  await stopBackend(); // the dialog blocks signal handling, so nothing may be left running behind it
  const launcher = path.join(repoRoot, 'Lemma.command');
  const canSetUp = fs.existsSync(launcher);
  const { response } = await dialog.showMessageBox({
    type: 'error', buttons: canSetUp ? ['Run Lemma.command', 'Quit'] : ['Quit'], defaultId: 0, message,
    detail: canSetUp ? `${detail}\n\nLemma.command installs what is missing (it asks first) and opens the app again.` : detail,
  });
  if (canSetUp && response === 0) openInTerminal(launcher);
  app.quit();
}

// Stops only a `make api` this app started: when make exited at once, the API belongs to someone else (launchd, VS Code).
// make dies before its uvicorn, so this waits until the whole process group is gone, and kills it after 3 s.
function stopBackend() {
  return new Promise((resolve) => {
    if (!child || child.exitCode !== null || child.signalCode) return resolve();
    const signal = (s) => { try { process.kill(-child.pid, s); return true; } catch { return false; /* group gone */ } };
    const started = Date.now();
    signal('SIGTERM');
    const tick = setInterval(() => {
      if (!signal(0)) { clearInterval(tick); resolve(); } else if (Date.now() - started > 3000) signal('SIGKILL');
    }, 100);
  });
}

// shortcut: waits for will-quit to stop the backend, so a hard-killed app (SIGKILL) can leave one behind.
app.on('will-quit', (e) => {
  if (stopping) return;
  stopping = true;
  e.preventDefault();
  // exit, not quit: with nothing to stop, a quit right after this preventDefault was dropped and the app stayed open
  // (2026-12-09). Windows are closed by now, so exit skips nothing.
  stopBackend().then(() => app.exit(0));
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

// Once the window shows: not signed in (or no claude command) → offer the sign-in, which runs in Terminal.
async function askClaude(status) {
  const state = await status;
  if ((state !== 'out' && state !== 'missing') || !win) return;
  const { response } = await dialog.showMessageBox(win, {
    type: 'info', buttons: ['Sign in to Claude', 'Later'], defaultId: 0, cancelId: 1,
    message: state === 'missing' ? 'Claude Code is not installed.' : 'Claude is not signed in.',
    detail: 'The bots and the AI news summary run on the claude command, on your Claude subscription. '
      + (state === 'missing' ? 'Sign in to Claude opens Terminal: it asks before installing Claude Code, then opens the sign-in page.'
        : 'Sign in to Claude opens Terminal and the sign-in page in your browser.')
      + ' Everything else works without it.',
  });
  if (response === 0) openInTerminal(path.join(repoRoot, 'scripts', 'claude-login.command'));
}

async function start() {
  const where = `Folder:\n${repoRoot}`;
  if (!fs.existsSync(path.join(repoRoot, '.venv', 'bin', 'python'))) {
    return fail('The backend is not installed yet.', `The Python environment (.venv) is missing.\n\n${where}`);
  }

  const PATH = await loginShellPath();
  const claude = claudeStatus(PATH); // asked while the backend starts
  child = spawn('make', ['api'], {
    cwd: repoRoot,
    env: { ...process.env, PATH },
    detached: true, // own process group, so the whole tree can be killed on quit
    stdio: ['ignore', 'ignore', 'pipe'],
  });
  child.stderr.on('data', (d) => { stderrTail = (stderrTail + d).slice(-1500); });
  child.on('error', (err) => { stderrTail += `\n${err.message}`; });
  const closed = new Promise((resolve) => child.once('close', resolve)); // stdio fully drained

  const state = await waitForBackend();
  if (state === 'exited') {
    await Promise.race([closed, new Promise((r) => setTimeout(r, 1000))]);
    const how = child.signalCode ? `It was stopped by signal ${child.signalCode}.` : `It exited with code ${child.exitCode}.`;
    const output = stderrTail.trim();
    const detail = child.signalCode && !output
      ? `${how}\n\nIt printed nothing, so it was stopped from outside, most likely by another copy of the app or a test quitting. Reopening the app should work.\n\n${where}`
      : `${how}\n\nLast output of make api:\n${output || '(nothing)'}\n\n${where}`;
    return fail('make api stopped right after starting.', detail);
  }
  if (state === 'timeout') {
    return fail(`make api did not answer within ${HEALTH_TIMEOUT_MS / 1000} seconds.`, `Last output of make api:\n${stderrTail.trim() || '(nothing)'}\n\n${where}`);
  }
  openWindow(API_PORT);
  win.once('show', () => askClaude(claude));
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
