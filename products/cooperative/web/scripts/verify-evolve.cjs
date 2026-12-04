// Regression checks for Evolve's deployment and branding changes; no backend needed.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const ts = require('typescript');

const root = path.resolve(__dirname, '..');
async function main() {
  const { loadProxyConfiguration } = require('../node_modules/@angular/build/src/utils/load-proxy-config.js');
  const proxy = await loadProxyConfiguration(root, 'proxy.conf.js');
  assert.equal(proxy['/fineract-provider'].target,
    process.env.FINERACT_DEV_URL || 'https://localhost:8443');

  // Execute the actual server getter, isolated from unrelated Angular injection.
  const file = path.join(root, 'src/app/settings/settings.service.ts');
  const tree = ts.createSourceFile(file, fs.readFileSync(file, 'utf8'), ts.ScriptTarget.Latest, true);
  const service = tree.statements.find(n => ts.isClassDeclaration(n) && n.name.text === 'SettingsService');
  const getter = service.members.find(n => ts.isGetAccessorDeclaration(n) && n.name.getText(tree) === 'server');
  const getServer = (switching, cached, configured) => vm.runInNewContext(
    `({ servers: ['https://fallback.example'], get server() ${getter.body.getText(tree)} }).server`,
    { environment: { allowServerSwitch: switching, baseApiUrl: configured },
      localStorage: { getItem: () => cached }, window: { location: { origin: 'https://evolve.example' } } });
  assert.equal(getServer('false', 'https://old-demo.example', 'https://configured.example'), 'https://configured.example');
  assert.equal(getServer('false', 'https://old-demo.example', ''), 'https://evolve.example');
  assert.equal(getServer('true', 'https://selected.example', 'https://configured.example'), 'https://selected.example');
  assert.equal(getServer('true', null, 'https://configured.example'), 'https://configured.example');

  const manifest = JSON.parse(fs.readFileSync(path.join(root, 'src/manifest.json')));
  assert.equal(manifest.name, 'Evolve Cooperative');
  for (const icon of manifest.icons) assert.ok(fs.existsSync(path.join(root, 'src', icon.src)), icon.src);
  assert.match(fs.readFileSync(path.join(root, 'src/index.html'), 'utf8'), /<title>Evolve Cooperative<\/title>/);
  console.log('PASS: Angular proxy mapping, fixed/selectable backend behavior, title and PWA icon paths.');
}
main().catch(error => { console.error(error); process.exitCode = 1; });
