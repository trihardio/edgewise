// Updates for the download (D-223). Every push to main publishes the code and the built screens as one small archive on
// the release tagged `app-update` (.github/workflows/app-update.yml). At launch the app compares that with what it runs,
// asks, then downloads, checks and unpacks it. The window around it (Electron) and uv stay as they are, so an update is
// about 14 MB instead of the 140 to 180 MB download. No Electron in this file: update.test.js runs it in plain node.
const { execFile } = require('child_process');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const FEED = 'https://api.github.com/repos/trihardio/edgewise/releases/tags/app-update';
const SAMPLE = 1024 * 1024; // the first MB is timed, to say how long the rest takes

const sha256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
/** What decides whether the libraries must be installed again. */
const libsHash = (dir) => sha256(['pyproject.toml', 'constraints.txt'].map((f) => fs.readFileSync(path.join(dir, f), 'utf8').replace(/\r\n/g, '\n')).join('\0'));

/** The repo is public (since 2026-12-23), so no login is needed. The person's own `gh` login is used when there is one: it raises GitHub's hourly limit. */
const githubToken = (PATH) => new Promise((resolve) => {
  execFile('gh', ['auth', 'token'], { timeout: 4000, env: { ...process.env, PATH }, windowsHide: true }, (err, out) => resolve(err ? null : out.trim() || null));
});

const headers = (token, accept) => ({ Accept: accept, 'User-Agent': 'desktop-app', ...(token ? { Authorization: `Bearer ${token}` } : {}) });

/** The newer version, or null: up to date, offline, or no access. `built` is the commit's time in ms. */
async function check({ built, token, feed = FEED }) {
  const get = (url, accept, extra = {}) => fetch(url, { headers: { ...headers(token, accept), ...extra }, signal: AbortSignal.timeout(15000) });
  const r = await get(feed, 'application/vnd.github+json');
  if (!r.ok) throw new Error(`GitHub answered ${r.status}`);
  const { assets = [] } = await r.json();
  const info = assets.find((a) => a.name === 'update.json');
  if (!info) return null;
  const m = await (await get(info.url, 'application/octet-stream')).json();
  if (!(m.built > built)) return null;
  const file = assets.find((a) => a.name === m.file);
  if (!file || !/^[0-9a-f]{64}$/.test(m.sha256)) return null; // a publish in progress: the next launch finds it
  const part = await get(file.url, 'application/octet-stream', { Range: `bytes=0-${SAMPLE - 1}` });
  const reader = part.body.getReader();
  await reader.read(); // the clock starts after the first piece: connecting is not download speed
  const from = Date.now();
  let got = 0;
  while (got < SAMPLE) { const { done, value } = await reader.read(); if (done) break; got += value.length; }
  await reader.cancel();
  return { ...m, url: file.url, size: file.size, seconds: Math.max(1, Math.round((file.size / Math.max(1, got)) * ((Date.now() - from) / 1000))) };
}

/** Download, compare the checksum, unpack into `dir`; returns the folder that holds the new code. */
async function fetchUpdate(up, { token, dir, onProgress = () => {} }) {
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const r = await fetch(up.url, { headers: headers(token, 'application/octet-stream'), signal: AbortSignal.timeout(20 * 60000) });
  if (!r.ok) throw new Error(`GitHub answered ${r.status}`);
  const parts = [];
  let got = 0;
  for await (const chunk of r.body) { parts.push(chunk); got += chunk.length; onProgress(got / up.size); }
  const buf = Buffer.concat(parts);
  if (sha256(buf) !== up.sha256) throw new Error('The download did not arrive whole (its checksum is different).');
  const archive = path.join(dir, 'update.tar.gz');
  fs.writeFileSync(archive, buf);
  await new Promise((resolve, reject) => execFile('tar', ['-xzf', archive, '-C', dir], { windowsHide: true }, (e) => (e ? reject(e) : resolve())));
  const code = path.join(dir, 'code');
  if (JSON.parse(fs.readFileSync(path.join(code, 'bundle.json'), 'utf8')).version !== up.version) throw new Error('The archive holds another version than announced.');
  return code;
}

module.exports = { check, fetchUpdate, githubToken, libsHash, sha256 };
