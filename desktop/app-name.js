// Reads app.name from config/settings.yaml, the only place the product name lives.
const fs = require('fs');
const path = require('path');

module.exports = function readName(repoRoot) {
  const yaml = fs.readFileSync(path.join(repoRoot, 'config', 'settings.yaml'), 'utf8');
  const m = yaml.match(/^app:[^\n]*\n(?:[ \t]+[^\n]*\n|[ \t]*\n)*?[ \t]+name:[ \t]*([^\n]+)/m);
  const name = m && m[1].replace(/\s+#.*$/, '').trim().replace(/^["']|["']$/g, '');
  if (!name || /[/:]/.test(name)) throw new Error('config/settings.yaml: app -> name is missing or has / or :');
  return name;
};
