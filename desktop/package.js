// Builds the app into desktop/out/. Name comes from config/settings.yaml (app -> name).
//   node package.js          dev build for this Mac: runs `make api` in this repo folder (make desktop-app)
//   node package.js --dist [--arch arm64|x64]
//                            a download for this platform (Mac or Windows): carries the code, uv and the pinned
//                            library versions, set up on first launch (make desktop-dist, D-203). Writes a .dmg (Mac) or .zip (Windows) in out/.
//   node package.js --update what installed downloads update to: the code and ui/dist, in out/update/ (any platform, D-223)
const { execFileSync } = require('child_process');
const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');
const readName = require('./app-name');
const { libsHash, sha256 } = require('./update');

const UV = '0.13.9'; // the uv the download installs Python with; bump with the one in use (`uv --version`)
const UV_TARGET = { 'darwin-arm64': 'aarch64-apple-darwin', 'darwin-x64': 'x86_64-apple-darwin', 'win32-x64': 'x86_64-pc-windows-msvc' };
// What the backend reads at run time (ROOT / ... in src/). scripts/research (2.4 GB of research data) stays out.
const CODE = ['src', 'config', 'agents', 'workflows', 'strategies', 'vault', 'pyproject.toml', 'README.md'];

const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : undefined; };
const sh = (cmd, args, opts = {}) => execFileSync(cmd, args, { stdio: ['ignore', 'pipe', 'inherit'], ...opts }).toString();

// The code in the work tree (tracked and new files, not git-ignored ones), the built UI and the pinned library versions, into dir/code.
function stageCode(repoRoot, dir, name) {
  const ui = path.join(repoRoot, 'ui', 'dist', 'index.html');
  if (!fs.existsSync(ui)) throw new Error('ui/dist is missing: run make ui-build first');
  const code = path.join(dir, 'code');
  const files = sh('git', ['ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', ...CODE, 'scripts', ':!scripts/research'], { cwd: repoRoot }).split('\0').filter(Boolean);
  for (const f of files) {
    const from = path.join(repoRoot, f);
    if (!fs.existsSync(from)) continue; // deleted in the work tree, not yet committed
    fs.mkdirSync(path.dirname(path.join(code, f)), { recursive: true });
    fs.copyFileSync(from, path.join(code, f));
    fs.chmodSync(path.join(code, f), fs.statSync(from).mode); // scripts/claude-login.command stays executable
  }
  fs.cpSync(path.join(repoRoot, 'ui', 'dist'), path.join(code, 'ui', 'dist'), { recursive: true });
  fs.copyFileSync(path.join(__dirname, 'constraints.txt'), path.join(code, 'constraints.txt'));
  const sha = sh('git', ['rev-parse', '--short', 'HEAD'], { cwd: repoRoot }).trim();
  const dirty = sh('git', ['status', '--porcelain', '--', ...CODE], { cwd: repoRoot }).trim() ? '-dirty' : '';
  // `built` orders the versions: the commit's time, the same in every download and update made from it; now for uncommitted work
  const built = dirty ? Date.now() : Number(sh('git', ['log', '-1', '--format=%ct'], { cwd: repoRoot })) * 1000;
  const bundle = { name, version: `${sha}${dirty}-${built}`, commit: sha, built };
  fs.writeFileSync(path.join(code, 'bundle.json'), JSON.stringify(bundle));
  return { code, files: files.length, bundle };
}

// uv for the target, checked against the .sha256 that Astral publishes beside it, into dir/bin.
function stageUv(dir, platform, arch) {
  const target = UV_TARGET[`${platform}-${arch}`];
  if (!target) throw new Error(`No uv build is set for ${platform}-${arch}`);
  const file = `uv-${target}.${platform === 'win32' ? 'zip' : 'tar.gz'}`;
  const url = `https://github.com/astral-sh/uv/releases/download/${UV}/${file}`;
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'uv-'));
  const archive = path.join(tmp, file);
  sh('curl', ['-fsSL', '-o', archive, url]);
  const want = sh('curl', ['-fsSL', `${url}.sha256`]).trim().split(/\s+/)[0];
  const got = crypto.createHash('sha256').update(fs.readFileSync(archive)).digest('hex');
  if (want !== got) throw new Error(`uv checksum mismatch for ${file}: expected ${want}, got ${got}`);
  sh('tar', ['-xf', archive, '-C', tmp]);
  const exe = platform === 'win32' ? 'uv.exe' : 'uv';
  const found = [path.join(tmp, exe), path.join(tmp, `uv-${target}`, exe)].find((p) => fs.existsSync(p));
  if (!found) throw new Error(`${exe} not found in ${file}`);
  const bin = path.join(dir, 'bin');
  fs.mkdirSync(bin, { recursive: true });
  fs.copyFileSync(found, path.join(bin, exe));
  fs.chmodSync(path.join(bin, exe), 0o755);
  fs.rmSync(tmp, { recursive: true, force: true });
  return bin;
}

// Mac: a disk image that opens as a window with the app, the Applications folder and an arrow between them (install/).
// The saved layout names the volume and the background, so both keep their names. Windows: a zip.
function pack(app, out, platform, tmp, name) {
  fs.rmSync(out, { force: true });
  if (platform !== 'darwin') return sh('tar', ['-a', '-c', '-f', out, '-C', path.dirname(app), path.basename(app)]); // Windows tar writes .zip by name
  const dir = path.join(tmp, 'window');
  fs.mkdirSync(path.join(dir, '.background'), { recursive: true });
  sh('ditto', [app, path.join(dir, `${name}.app`)]);
  fs.symlinkSync('/Applications', path.join(dir, 'Applications'));
  fs.copyFileSync(path.join(__dirname, 'install', 'background.tiff'), path.join(dir, '.background', 'background.tiff'));
  fs.copyFileSync(path.join(__dirname, 'install', 'DS_Store'), path.join(dir, '.DS_Store'));
  // APFS, not HFS+: HFS+ rewrites accents in file names ("Itô's Lemma.md"), which breaks the signature, and macOS then calls the app damaged
  sh('hdiutil', ['create', '-quiet', '-volname', name, '-srcfolder', dir, '-fs', 'APFS', '-format', 'UDZO', '-ov', out]);
  const at = path.join(tmp, 'mounted');
  fs.mkdirSync(at);
  sh('hdiutil', ['attach', '-quiet', '-nobrowse', '-readonly', '-mountpoint', at, out]);
  try { sh('codesign', ['--verify', '--deep', '--strict', path.join(at, `${name}.app`)]); } finally { sh('hdiutil', ['detach', '-quiet', '-force', at]); }
}

function packUpdate(repoRoot, tmp, name) {
  const { code, files, bundle } = stageCode(repoRoot, tmp, name);
  const out = path.join(__dirname, 'out', 'update');
  fs.rmSync(out, { recursive: true, force: true });
  fs.mkdirSync(out, { recursive: true });
  const file = `update-${bundle.version}.tar.gz`;
  sh('tar', ['-czf', path.join(out, file), '-C', tmp, 'code'], { env: { ...process.env, COPYFILE_DISABLE: '1' } }); // no ._ files from a Mac
  const buf = fs.readFileSync(path.join(out, file));
  fs.writeFileSync(path.join(out, 'update.json'), JSON.stringify({ version: bundle.version, commit: bundle.commit, built: bundle.built, file, sha256: sha256(buf), libs: libsHash(code) }));
  console.log(`\nBuilt: ${path.join(out, file)} (${(buf.length / 1e6).toFixed(1)} MB, ${files} files)`);
}

async function main() {
  if (process.argv.includes('--update')) {
    const root = path.resolve(__dirname, '..'), dir = fs.mkdtempSync(path.join(os.tmpdir(), 'desktop-upd-'));
    try { return packUpdate(root, dir, readName(root)); } finally { fs.rmSync(dir, { recursive: true, force: true }); }
  }
  const { packager } = require('@electron/packager');
  const dist = process.argv.includes('--dist');
  const platform = process.platform; // a download is built on its own platform (CI: macos and windows runners)
  const arch = arg('--arch') || process.arch;
  const repoRoot = path.resolve(__dirname, '..');
  const name = readName(repoRoot);
  const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const icon = path.join(__dirname, 'icon', platform === 'win32' ? 'icon.ico' : 'icon.icns');
  if (!fs.existsSync(icon)) throw new Error(`${path.relative(__dirname, icon)} is missing: run bash icon/build-icon.sh`);
  if (dist && !['darwin', 'win32'].includes(platform)) throw new Error('Downloads are built on a Mac or on Windows');
  if (!dist && platform !== 'darwin') throw new Error('The dev build is Mac only; use --dist');

  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'desktop-pkg-'));
  let extraResource;
  if (dist) {
    const { code, files } = stageCode(repoRoot, tmp, name);
    console.log(`Staged ${files} files of code and ui/dist.`);
    extraResource = [code, stageUv(tmp, platform, arch)];
  } else {
    const rootFile = path.join(tmp, 'repo-root.json'); // extraResource copies it into Contents/Resources before signing
    fs.writeFileSync(rootFile, JSON.stringify({ repoRoot, name }));
    extraResource = [rootFile];
  }

  try {
    const [appDir] = await packager({
      dir: __dirname,
      out: path.join(__dirname, 'out', dist ? 'dist' : ''),
      name,
      platform,
      arch,
      icon,
      appBundleId: `local.terminal.${slug}`,
      appCopyright: 'Personal use',
      win32metadata: { ProductName: name, FileDescription: name },
      extraResource,
      overwrite: true,
      prune: false, // node_modules is ignored below instead: main.js has no runtime dependencies
      ignore: [/^\/node_modules($|\/)/, /^\/out($|\/)/, /^\/icon($|\/)/, /^\/install($|\/)/, /^\/package\.js$/, /^\/package-lock\.json$/,
        /^\/README\.md$/, /^\/update\.test\.js$/, /^\/constraints\.txt$/],
    });
    const app = platform === 'darwin' ? path.join(appDir, `${name}.app`) : appDir;
    if (!dist) return console.log(`\nBuilt: ${app}`);
    // Unsigned download: an ad-hoc signature keeps macOS from calling the app "damaged" once packager has edited it.
    if (platform === 'darwin') sh('codesign', ['--force', '--deep', '--sign', '-', app]);
    const out = path.join(__dirname, 'out', `${name}-${platform === 'darwin' ? 'mac' : 'windows'}-${arch}.${platform === 'darwin' ? 'dmg' : 'zip'}`);
    pack(app, out, platform, tmp, name);
    console.log(`\nBuilt: ${out} (${(fs.statSync(out).size / 1e6).toFixed(0)} MB)`);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

main().catch((err) => { console.error(err.message); process.exit(1); });
