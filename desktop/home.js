// Where saved things live: `Lemma` in the computer's app-data folder. Versions before 2026-12-24 used `Edgewise`, the app's first
// name, so the first start of a newer one moves that folder over. No Electron in this file: home.test.js runs it in plain node.
const fs = require('fs');
const path = require('path');

/** Chromium's lock names the process that has the folder open. (Windows refuses to move a folder in use, so it needs no check.) */
function inUse(dir) {
  try { process.kill(Number(fs.readlinkSync(path.join(dir, 'SingletonLock')).split('-').pop()), 0); return true; } catch { return false; }
}

/** A download's Python finds the code through a path written in site-packages/*.pth: point it at the new place. */
function repoint(home, old) {
  const venv = path.join(home, 'code', '.venv');
  const libs = [path.join(venv, 'Lib', 'site-packages')]; // Windows; a Mac has one lib/python3.x
  try { for (const v of fs.readdirSync(path.join(venv, 'lib'))) libs.push(path.join(venv, 'lib', v, 'site-packages')); } catch { /* not set up yet */ }
  for (const dir of libs.filter((d) => fs.existsSync(d))) {
    for (const f of fs.readdirSync(dir).filter((n) => n.endsWith('.pth'))) {
      const s = fs.readFileSync(path.join(dir, f), 'utf8');
      if (s.includes(old)) fs.writeFileSync(path.join(dir, f), s.replaceAll(old, home));
    }
  }
}

/** The folder to use. When the old one cannot be moved it stays in use, and the next start tries again. Nothing is deleted. */
function savedFolder(appData) {
  const home = path.join(appData, 'Lemma'), old = path.join(appData, 'Edgewise');
  if (fs.existsSync(home) || !fs.existsSync(old)) return home;
  if (inUse(old)) return old;
  try { fs.renameSync(old, home); } catch { return old; }
  try { repoint(home, old); } catch {
    try { fs.renameSync(home, old); repoint(old, home); } catch { return fs.existsSync(home) ? home : old; } // half done: put it back
    return old;
  }
  return home;
}

module.exports = { savedFolder };
