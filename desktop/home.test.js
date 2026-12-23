// node --test desktop/home.test.js
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { test } = require('node:test');
const { savedFolder } = require('./home');

function appData(...names) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'home-'));
  for (const n of names) { fs.mkdirSync(path.join(dir, n)); fs.writeFileSync(path.join(dir, n, 'window-state.json'), n); }
  return dir;
}
const at = (...p) => fs.readFileSync(path.join(...p), 'utf8');

test('the old folder moves over once, and Python still finds the code', () => {
  const dir = appData('Edgewise'), old = path.join(dir, 'Edgewise'), home = path.join(dir, 'Lemma');
  const libs = path.join('code', '.venv', 'lib', 'python3.13', 'site-packages');
  fs.mkdirSync(path.join(old, libs), { recursive: true });
  fs.writeFileSync(path.join(old, libs, '_editable_impl_lemma.pth'), path.join(old, 'code', 'src'));
  assert.equal(savedFolder(dir), home);
  assert.equal(at(home, 'window-state.json'), 'Edgewise');
  assert.equal(at(home, libs, '_editable_impl_lemma.pth'), path.join(home, 'code', 'src'));
  assert.equal(fs.existsSync(old), false);
  assert.equal(savedFolder(dir), home);
});

test('a new install and a folder that is already there are left as they are', () => {
  const empty = appData(), both = appData('Edgewise', 'Lemma');
  assert.equal(savedFolder(empty), path.join(empty, 'Lemma'));
  assert.equal(savedFolder(both), path.join(both, 'Lemma'));
  assert.equal(at(both, 'Lemma', 'window-state.json'), 'Lemma');
  assert.equal(at(both, 'Edgewise', 'window-state.json'), 'Edgewise');
});

test('a folder in use, or one that cannot be moved, stays where it is', { skip: process.platform === 'win32' }, () => {
  const busy = appData('Edgewise');
  fs.symlinkSync(`host-${process.pid}`, path.join(busy, 'Edgewise', 'SingletonLock'));
  assert.equal(savedFolder(busy), path.join(busy, 'Edgewise'));
  const locked = appData('Edgewise');
  fs.chmodSync(locked, 0o500);
  try { assert.equal(savedFolder(locked), path.join(locked, 'Edgewise')); } finally { fs.chmodSync(locked, 0o700); }
  assert.equal(at(locked, 'Edgewise', 'window-state.json'), 'Edgewise');
});
