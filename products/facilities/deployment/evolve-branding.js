/* Evolve Facilities co-brand. Upstream openMAINT logos and legal links remain visible. */
(function () {
    'use strict';
    function brand() {
        if (document.title && !document.title.startsWith('Evolve Facilities | ')) {
            document.title = 'Evolve Facilities | ' + document.title;
        }
        if (!window.Ext || !Ext.ComponentQuery) return;
        Ext.ComponentQuery.query('main-header-header').forEach(function (header) {
            if (!header.down('#evolveFacilitiesBrand') && !document.querySelector('[data-testid="header-evolve-facilities"]')) {
                header.insert(0, {
                    xtype: 'tbtext',
                    itemId: 'evolveFacilitiesBrand',
                    text: 'Evolve Facilities',
                    style: 'font-weight:700;color:#ffffff;padding-right:16px;',
                    autoEl: {'data-testid': 'header-evolve-facilities'}
                });
            }
        });
    }
    window.addEventListener('load', brand);
    window.setInterval(brand, 1500);
}());
