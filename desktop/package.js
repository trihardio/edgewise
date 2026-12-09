// Builds the .app into desktop/out/. Name comes from config/settings.yaml (app -> name).
const fs = require('fs');
const os = require('os');
const path = require('path');
const { packager } = require('@electron/packager');
const readName = require('./app-name');

async function main() {
  const repoRoot = path.resolve(__dirname, '..');
  const name = readName(repoRoot);
  const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const icon = path.join(__dirname, 'icon', 'icon.icns');
  if (!fs.existsSync(icon)) throw new Error('icon/icon.icns is missing: run bash icon/build-icon.sh');

  // extraResource copies this file into Contents/Resources before the app is signed
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'desktop-pkg-'));
  const rootFile = path.join(tmp, 'repo-root.json');
  fs.writeFileSync(rootFile, JSON.stringify({ repoRoot, name }));

  try {
    const [appDir] = await packager({
      dir: __dirname,
      out: path.join(__dirname, 'out'),
      name,
      platform: 'darwin',
      arch: process.arch, // arm64 or x64: the Mac it is built on
      icon,
      appBundleId: `local.terminal.${slug}`,
      extraResource: [rootFile],
      overwrite: true,
      prune: false, // node_modules is ignored below instead: main.js has no runtime dependencies
      ignore: [/^\/node_modules($|\/)/, /^\/out($|\/)/, /^\/icon($|\/)/, /^\/package\.js$/, /^\/package-lock\.json$/, /^\/README\.md$/],
    });
    console.log(`\nBuilt: ${path.join(appDir, `${name}.app`)}`);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

main().catch((err) => { console.error(err.message); process.exit(1); });
