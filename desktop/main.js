// Electron main process: starts the backend, shows its web UI in one window, checks the Claude login.
// Two kinds of build (D-203):
// - a dev build (`make desktop-app`) runs `make api` in the repo folder it was built from (D-181), Mac only;
// - a download (`make desktop-dist`, Mac or Windows) carries the code in resources/code and uv in resources/bin. Its first
//   launch copies the code to the user's app-data folder, installs Python and the libraries there, then runs uvicorn.
const { app, BrowserWindow, Menu, dialog, screen, shell } = require('electron');
const { spawn, execFile } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');
const { savedFolder } = require('./home');
const readName = require('./app-name');
const claudeStatus = require('./claude-login');
const update = require('./update');

const HEALTH_TIMEOUT_MS = 40000;
// A download's first start after set-up imports every library cold (and Windows Defender scans each file): give it longer.
const healthMs = () => (bundle ? 180000 : HEALTH_TIMEOUT_MS);

const WIN = process.platform === 'win32';
// Saved UI state (plans, watchlist, window size). home.js brings it over from the folder made under the app's first name.
// LEMMA_HOME (tests): a separate storage and code folder, so a test copy runs beside the real app.
app.setPath('userData', process.env.LEMMA_HOME ? path.join(process.env.LEMMA_HOME, 'user') : savedFolder(app.getPath('appData')));

// Unpackaged: repo is the parent of desktop/. Dev build: package.js wrote the path (and name) at build time.
// Download: the code ships inside the app and runs from app data (LEMMA_HOME moves it, for tests).
const res = (f) => path.join(process.resourcesPath, f);
const baked = app.isPackaged && fs.existsSync(res('repo-root.json')) ? require(res('repo-root.json')) : null;
const bundle = app.isPackaged && !baked ? JSON.parse(fs.readFileSync(res(path.join('code', 'bundle.json')), 'utf8')) : null;
const repoRoot = baked ? baked.repoRoot
  : bundle ? (process.env.LEMMA_HOME ? path.join(process.env.LEMMA_HOME, 'code') : path.join(app.getPath('userData'), 'code')) : path.resolve(__dirname, '..');
const appName = baked ? baked.name : bundle ? bundle.name : readName(repoRoot);
app.setName(appName);
const venvPython = path.join(repoRoot, '.venv', WIN ? 'Scripts' : 'bin', WIN ? 'python.exe' : 'python');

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
const API_PORT = Number(process.env.LEMMA_PORT) || 8000; // LEMMA_PORT: tests run a download beside the dev API

// Finder launches get a minimal PATH; `make api` and the `claude` CLI need the user's. ~/.local/bin is where
// Anthropic's installer puts `claude` (Lemma.command may have just installed it).
function loginShellPath() {
  if (WIN) return Promise.resolve(`${process.env.PATH || ''};${path.join(app.getPath('home'), '.local', 'bin')}`);
  return new Promise((resolve) => {
    execFile(process.env.SHELL || '/bin/zsh', ['-ilc', 'echo -n "$PATH"'], { timeout: 5000 }, (err, out) => {
      const p = (err ? '' : out.split('\n').pop().trim()) || process.env.PATH || '/usr/bin:/bin';
      resolve(`${p}:${path.join(app.getPath('home'), '.local', 'bin')}`);
    });
  });
}

// Lemma.command (or the login part of it) in a Terminal window: it asks before installing anything.
function openInTerminal(file) {
  if (WIN) return claudeLoginWindows();
  execFile('open', ['-a', 'Terminal', file], (err) => {
    if (err) dialog.showErrorBox('Terminal did not open.', `Open this file by hand:\n${file}\n\n${err.message}`);
  });
}

// Windows: what scripts/claude-login.command does on a Mac, in PowerShell: it asks before installing Claude Code.
function claudeLoginWindows() {
  const ps = "$c = (Get-Command claude -ErrorAction SilentlyContinue).Source; "
    + "if (-not $c) { Read-Host 'Claude Code is not installed. Press Enter to install it with Anthropic''s installer, or close this window'; "
    + "irm https://claude.ai/install.ps1 | iex; $c = $env:USERPROFILE + '\\.local\\bin\\claude.exe' }; "
    + "& $c auth login --claudeai";
  // detached on Windows = its own console window; no double quotes inside `ps`, so Windows' argument quoting cannot split it
  spawn('powershell.exe', ['-NoExit', '-Command', ps], { detached: true, stdio: 'ignore' }).unref();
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
  const deadline = Date.now() + healthMs();
  while (Date.now() < deadline) {
    if (await healthy(API_PORT)) return 'ok';
    if (child && (child.signalCode || (child.exitCode !== null && child.exitCode !== 0))) return 'exited';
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
    if (WIN) return execFile('taskkill', ['/pid', String(child.pid), '/T', '/F'], () => resolve()); // the whole tree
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
let booting = true; // the set-up window closes before the main one opens: that gap must not quit the app
app.on('window-all-closed', () => { if (!booting) app.quit(); });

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
  booting = false;
  const uiBuilt = fs.existsSync(path.join(repoRoot, 'ui', 'dist', 'index.html'));
  const target = uiBuilt ? `http://127.0.0.1:${port}/` : null;
  const origin = target ? new URL(target).origin : 'null'; // file:// pages have origin "null"

  win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 1100, minHeight: 700,
    ...loadBounds(),
    backgroundColor: '#09090a', // tokens.css --chrome, so opening shows no flash of another colour
    show: false,
    ...(WIN ? {} : { titleBarStyle: 'hiddenInset' }),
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

// A download's first launch (and the first after an update): copy the code out of the app, then install Python 3.13
// and the libraries with the bundled uv, pinned to the versions the app was built and tested with (constraints.txt).
// The marker is written last, so a launch that failed half way sets up again.
function run(cmd, args, onLine) {
  return new Promise((resolve, reject) => {
    const p = spawn(cmd, args, { cwd: repoRoot, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] });
    let tail = '';
    const take = (d) => { tail = (tail + d).slice(-1500); const line = String(d).trim().split('\n').pop(); if (line) onLine(line); };
    p.stdout.on('data', take);
    p.stderr.on('data', take);
    p.on('error', reject);
    p.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`${path.basename(cmd)} exited with code ${code}.\n\n${tail.trim()}`))));
  });
}

// Which version sits in the code folder: the one this app came with, or a newer one it updated to (update.js).
const marker = path.join(repoRoot, '.bundle.json');
const installed = () => { try { return JSON.parse(fs.readFileSync(marker, 'utf8')); } catch { return null; /* first launch, or an update that stopped half way */ } };
const markInstalled = (b) => fs.writeFileSync(marker, JSON.stringify({ version: b.version, built: b.built, at: new Date().toISOString() }));
const installLibs = (say) => run(res(path.join('bin', WIN ? 'uv.exe' : 'uv')), ['pip', 'install', '--python', venvPython, '-e', '.[all]', '-c', 'constraints.txt'], (l) => say(l.slice(0, 100)));

async function progressWindow(title, text) {
  const setup = new BrowserWindow({ width: 640, height: 420, resizable: false, backgroundColor: '#09090a', ...(WIN ? {} : { titleBarStyle: 'hiddenInset' }),
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true } });
  await setup.loadFile(path.join(__dirname, 'setup.html'));
  const say = (t) => { if (!setup.isDestroyed()) setup.webContents.executeJavaScript(`document.getElementById('step').textContent = ${JSON.stringify(t)}`).catch(() => {}); };
  const close = () => { if (!setup.isDestroyed()) setup.destroy(); };
  if (title) await setup.webContents.executeJavaScript(`document.title = document.querySelector('h1').textContent = ${JSON.stringify(title)}; document.querySelector('main p').textContent = ${JSON.stringify(text)}; 0`);
  return { say, close };
}

/** Returns what closes its window. macOS ends an app about 2 s after its last window closes, so it stays until the main one shows. */
async function setUp() {
  const have = installed();
  if (have && fs.existsSync(venvPython) && (have.version === bundle.version || (have.built || 0) >= bundle.built)) return () => {};

  const { say, close } = await progressWindow();
  try {
    say('Copying the app files');
    // shortcut: files deleted in a later version stay behind in the copy; harmless unless a later version must not find one
    fs.cpSync(res('code'), repoRoot, { recursive: true, force: true }); // data/ and .env are not in the bundle, so they stay
    const uv = res(path.join('bin', WIN ? 'uv.exe' : 'uv'));
    say('Installing Python 3.13');
    await run(uv, ['venv', '--python', '3.13', '--allow-existing', '.venv'], (l) => say(`Installing Python 3.13: ${l.slice(0, 80)}`));
    say('Installing the libraries (the longest step)');
    await installLibs(say);
    markInstalled(bundle);
    say(`Starting ${appName}`);
    return close;
  } catch (e) {
    close();
    throw e;
  }
}

// Asked on every launch of a download, beside the start, so a slow or missing connection never holds the app up.
async function findUpdate(PATH) {
  const token = await update.githubToken(PATH);
  const up = await update.check({ built: installed()?.built || bundle.built, token });
  return up && { up, token };
}

async function offerUpdate(found) {
  const f = await found.catch((e) => { console.error(`No update check: ${e.message}`); return null; });
  if (!f || !win) return;
  const { up, token } = f;
  const newLibs = up.libs !== update.libsHash(repoRoot);
  const { response } = await dialog.showMessageBox(win, {
    type: 'info', buttons: ['Update now', 'Later'], defaultId: 0, cancelId: 1,
    message: `A newer version of ${appName} is ready. Update now?`,
    detail: `Download: ${(up.size / 1e6).toFixed(0)} MB, about ${up.seconds} second${up.seconds === 1 ? '' : 's'} on this connection. `
      + (newLibs ? 'It also installs new libraries, which can take a few minutes. ' : '')
      + 'The app then opens again by itself. Your trades, data and keys stay.',
  });
  if (response !== 0) return;
  const { say, close } = await progressWindow('Updating', `${appName} opens again by itself when this is done.`);
  const dir = path.join(path.dirname(repoRoot), 'code-update');
  try {
    let shown = -1;
    const code = await update.fetchUpdate(up, { token, dir, onProgress: (p) => { const n = Math.floor(p * 100); if (n !== shown) say(`Downloading, ${shown = n}%`); } });
    say('Installing');
    if (win) win.destroy();
    await stopBackend();
    fs.rmSync(marker, { force: true }); // stopped half way from here on: the next launch sets up from the app's own copy
    fs.cpSync(code, repoRoot, { recursive: true, force: true });
    if (newLibs) await installLibs(say);
    markInstalled(up);
  } catch (e) {
    console.error(`Update failed: ${e.stack}`);
    close();
    await dialog.showMessageBox({ type: 'warning', buttons: ['OK'], message: 'The update did not finish.', detail: `${e.message}\n\nNothing of yours was lost. ${win ? 'The app keeps running as it was and asks again next time.' : 'The app opens again and repairs itself.'}` });
    if (win) return;
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
  app.relaunch();
  app.quit();
}

async function start() {
  const where = `Folder:\n${repoRoot}`;
  let closeSetup = () => {};
  if (bundle) {
    try { closeSetup = await setUp(); } catch (e) {
      return fail('Setting up did not finish.', `${e.message}\n\nCheck the internet connection, then open the app again: it starts the set-up over.\n\n${where}`);
    }
  } else if (!fs.existsSync(venvPython)) {
    return fail('The backend is not installed yet.', `The Python environment (.venv) is missing.\n\n${where}`);
  }

  const PATH = await loginShellPath();
  const claude = claudeStatus(PATH); // asked while the backend starts
  const found = bundle ? findUpdate(PATH) : null;
  if (found) found.catch(() => {}); // offerUpdate reports it
  const greet = async () => { closeSetup(); if (found) await offerUpdate(found); askClaude(claude); };
  // A download starts uvicorn itself, unless an API already answers (a dev API on this machine): the app then uses that one.
  const [cmd, args] = bundle
    ? [venvPython, ['-m', 'uvicorn', 'lemma.api.app:app', '--host', '127.0.0.1', '--port', String(API_PORT), '--timeout-graceful-shutdown', '5']]
    : ['make', ['api']];
  if (bundle && await healthy(API_PORT)) {
    openWindow(API_PORT);
    win.once('show', greet);
    return;
  }
  child = spawn(cmd, args, {
    cwd: repoRoot,
    env: { ...process.env, PATH, PYTHONUTF8: '1' }, // Windows reads files as cp1252 without it; the vault and configs are UTF-8
    detached: !WIN, // own process group (Mac), so the whole tree can be killed on quit; Windows uses taskkill /T
    windowsHide: true,
    stdio: ['ignore', 'ignore', 'pipe'],
  });
  child.stderr.on('data', (d) => { stderrTail = (stderrTail + d).slice(-1500); });
  child.on('error', (err) => { stderrTail += `\n${err.message}`; });
  const closed = new Promise((resolve) => child.once('close', resolve)); // stdio fully drained

  const what = bundle ? 'The backend' : 'make api';
  const state = await waitForBackend();
  if (state === 'exited') {
    await Promise.race([closed, new Promise((r) => setTimeout(r, 1000))]);
    const how = child.signalCode ? `It was stopped by signal ${child.signalCode}.` : `It exited with code ${child.exitCode}.`;
    const output = stderrTail.trim();
    const detail = child.signalCode && !output
      ? `${how}\n\nIt printed nothing, so it was stopped from outside, most likely by another copy of the app or a test quitting. Reopening the app should work.\n\n${where}`
      : `${how}\n\nLast output of ${what}:\n${output || '(nothing)'}\n\n${where}`;
    return fail(`${what} stopped right after starting.`, detail);
  }
  if (state === 'timeout') {
    return fail(`${what} did not answer within ${healthMs() / 1000} seconds.`, `Last output of ${what}:\n${stderrTail.trim() || '(nothing)'}\n\n${where}`);
  }
  openWindow(API_PORT);
  win.once('show', greet);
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
