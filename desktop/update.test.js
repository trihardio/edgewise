// node --test desktop/update.test.js   (a local server stands in for GitHub)
const assert = require('node:assert/strict');
const { execFileSync } = require('child_process');
const fs = require('fs');
const http = require('http');
const os = require('os');
const path = require('path');
const { test } = require('node:test');
const { check, fetchUpdate, sha256 } = require('./update');

async function feed(change = {}) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'upd-'));
  fs.mkdirSync(path.join(tmp, 'code', 'src'), { recursive: true });
  fs.writeFileSync(path.join(tmp, 'code', 'bundle.json'), JSON.stringify({ version: 'new' }));
  fs.writeFileSync(path.join(tmp, 'code', 'src', 'a.py'), 'x = 1\n');
  execFileSync('tar', ['-czf', path.join(tmp, 'u.tar.gz'), '-C', tmp, 'code']);
  const buf = fs.readFileSync(path.join(tmp, 'u.tar.gz'));
  const manifest = { version: 'new', built: 200, file: 'u.tar.gz', sha256: sha256(buf), libs: 'x', ...change };
  const seen = [];
  const server = http.createServer((req, res) => {
    seen.push(req.headers.authorization);
    if (req.url === '/feed') return res.end(JSON.stringify({ assets: [{ name: 'update.json', url: `${base}/m` }, { name: 'u.tar.gz', url: `${base}/f`, size: buf.length }] }));
    if (req.url === '/moved') { res.writeHead(301, { Location: `${base}/feed` }); return res.end(); } // what GitHub answers after a repo is renamed
    if (req.url === '/m') return res.end(JSON.stringify(manifest));
    if (req.url === '/f') return res.end(buf);
    res.statusCode = 404;
    return res.end();
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  return { base, seen, tmp, close: () => { server.close(); server.closeAllConnections(); fs.rmSync(tmp, { recursive: true, force: true }); } };
}

test('a newer build is offered with its size and time, then unpacked', async () => {
  const f = await feed();
  try {
    const up = await check({ built: 100, token: 't', feed: `${f.base}/feed` });
    assert.ok(up.size > 0 && up.seconds >= 1);
    assert.ok(f.seen.every((h) => h === 'Bearer t'));
    const code = await fetchUpdate(up, { token: 't', dir: path.join(f.tmp, 'new') });
    assert.equal(fs.readFileSync(path.join(code, 'src', 'a.py'), 'utf8'), 'x = 1\n');
  } finally { f.close(); }
});

test('a renamed repo is followed, login included', async () => {
  const f = await feed();
  try {
    assert.equal((await check({ built: 100, token: 't', feed: `${f.base}/moved` })).version, 'new');
    assert.ok(f.seen.every((h) => h === 'Bearer t'));
  } finally { f.close(); }
});

test('the same or an older build is not offered; no access is an error the app keeps quiet about', async () => {
  const f = await feed();
  try {
    assert.equal(await check({ built: 200, feed: `${f.base}/feed` }), null);
    await assert.rejects(check({ built: 1, feed: `${f.base}/nothing` }), /404/);
  } finally { f.close(); }
});

test('a changed archive is refused before anything is unpacked', async () => {
  const f = await feed({ sha256: 'a'.repeat(64) });
  try {
    const up = await check({ built: 100, feed: `${f.base}/feed` });
    await assert.rejects(fetchUpdate(up, { dir: path.join(f.tmp, 'new') }), /checksum/);
    assert.equal(fs.existsSync(path.join(f.tmp, 'new', 'code')), false);
  } finally { f.close(); }
});
