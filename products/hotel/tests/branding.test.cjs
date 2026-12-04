const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { parseHTML } = require('linkedom');
const PhpParser = require('php-parser');
const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'core/modules/evolvebrand/views/js/evolve.js'), 'utf8');
const fixtures = [
  '<div id="login"><img id="logo" src="qloapps.png"><div id="shop-img"><img src="mascot.png"></div></div>',
  '<a id="header_shopversion"><span id="shop_version">1.8.0</span></a><form id="booking-form"><input name="guest" value="Existing guest"></form>',
  '<div id="header_logo"><img class="logo" src="hotel.png"></div><footer><a href="https://qloapps.com">QloApps</a></footer>',
];
for (const fixture of fixtures) {
  const { window, document } = parseHTML('<html><head><title>Reception (QloApps™)</title><link rel="icon" href="favicon.ico"></head><body>' + fixture + '</body></html>');
  window.evolveHotelBrand = {name:'Evolve Hotel',logo:'/hotel/modules/evolvebrand/views/img/evolve-hotel.svg',mark:'/hotel/modules/evolvebrand/views/img/evolve-mark.svg'};
  vm.runInNewContext(source, { window, document });
  vm.runInNewContext(source, { window, document });
  assert.equal(document.title, 'Reception · Evolve Hotel');
  assert.ok(document.documentElement.classList.contains('evolve-hotel'));
  assert.equal(document.querySelector('link[rel="icon"]').getAttribute('href'), window.evolveHotelBrand.mark);
  document.querySelectorAll('.evolve-hotel-wordmark').forEach(logo => {
    assert.equal(logo.getAttribute('src'), window.evolveHotelBrand.logo);
    assert.equal(logo.getAttribute('alt'), 'Evolve Hotel');
  });
  if (document.getElementById('header_shopversion')) {
    assert.equal(document.querySelectorAll('#header_shopversion .evolve-hotel-wordmark').length, 1);
    assert.equal(document.getElementById('shop_version').textContent, '1.8.0');
    assert.equal(document.querySelector('[name="guest"]').getAttribute('value'), 'Existing guest');
  }
  if (document.querySelector('footer')) assert.equal(document.querySelector('footer a').textContent, 'QloApps');
}
const parser = new PhpParser({ parser: { phpVersion: '8.3', suppressErrors: false } });
for (const relative of ['core/modules/evolvebrand/evolvebrand.php', 'scripts/configure.php']) {
  parser.parseCode(fs.readFileSync(path.join(root, relative), 'utf8'), relative);
}
console.log('PASS: login, back office, storefront, subdirectory paths, idempotence, preserved records/attribution, and PHP syntax.');
