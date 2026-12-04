/* Evolve Hotel presentation. Copyright (c) 2026 Evolve. OSL-3.0. */
(function () {
    'use strict';
    function applyBrand() {
        var brand = window.evolveHotelBrand;
        if (!brand || !brand.name || !brand.logo) return;
        document.documentElement.classList.add('evolve-hotel');
        var title = document.title.replace(/\s*\(QloApps[™®]?\)/g, '').trim();
        if (title.indexOf(brand.name) === -1) {
            document.title = title ? title + ' · ' + brand.name : brand.name;
        }
        document.querySelectorAll('#login #logo, #header_logo img.logo').forEach(function (logo) {
            logo.src = brand.logo;
            logo.alt = brand.name;
            logo.classList.add('evolve-hotel-wordmark');
        });
        var mascot = document.querySelector('#login #shop-img img');
        if (mascot) { mascot.src = brand.mark; mascot.alt = brand.name; }
        var header = document.getElementById('header_shopversion');
        if (header && !header.querySelector('.evolve-hotel-wordmark')) {
            var img = document.createElement('img');
            img.src = brand.logo;
            img.alt = brand.name;
            img.className = 'evolve-hotel-wordmark';
            header.insertBefore(img, header.firstChild);
            header.setAttribute('aria-label', brand.name);
        }
        document.querySelectorAll('link[rel="icon"], link[rel="shortcut icon"]').forEach(function (icon) {
            icon.href = brand.mark;
            icon.type = 'image/svg+xml';
        });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', applyBrand);
    else applyBrand();
}());
