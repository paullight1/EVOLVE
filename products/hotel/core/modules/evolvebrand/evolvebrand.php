<?php
/**
 * Evolve Hotel presentation module. Copyright (c) 2026 Evolve.
 * SPDX-License-Identifier: OSL-3.0
 * Original extension; upstream business logic and attribution are retained.
 */
if (!defined('_PS_VERSION_')) {
    exit;
}

/** Adds Evolve's presentation through QloApps hooks without changing bookings. */
class EvolveBrand extends Module
{
    /** Construct the module metadata. */
    public function __construct()
    {
        $this->name = 'evolvebrand';
        $this->tab = 'front_office_features';
        $this->version = '1.0.0';
        $this->author = 'Evolve';
        $this->need_instance = 0;
        $this->bootstrap = true;
        parent::__construct();
        $this->displayName = $this->l('Evolve Hotel');
        $this->description = $this->l('Evolve presentation for hotel reservations, reception and guest services.');
    }

    /** Register presentation hooks; no business records or credentials are changed. */
    public function install()
    {
        return parent::install() && $this->registerHook(array(
            'displayHeader',
            'actionAdminControllerSetMedia',
            'actionAdminLoginControllerSetMedia',
            'displayFooter',
        ));
    }

    /** Remove hook bindings using the standard module lifecycle. */
    public function uninstall()
    {
        return parent::uninstall();
    }

    /** Load storefront branding and application metadata. */
    public function hookDisplayHeader($params)
    {
        $this->addBrandAssets();
        return '<meta name="application-name" content="Evolve Hotel" />'
            .'<meta name="theme-color" content="#087443" />';
    }

    /** Load the authenticated administration theme. */
    public function hookActionAdminControllerSetMedia($params)
    {
        $this->addBrandAssets();
    }

    /** Load the login theme through its dedicated upstream hook. */
    public function hookActionAdminLoginControllerSetMedia($params)
    {
        $this->addBrandAssets();
    }

    /** Identify the product and its upstream foundation without replacing legal notices. */
    public function hookDisplayFooter($params)
    {
        return $this->display(__FILE__, 'views/templates/hook/attribution.tpl');
    }

    /** Register subdirectory-safe assets and structured JavaScript configuration. */
    private function addBrandAssets()
    {
        $this->context->controller->addCSS($this->_path.'views/css/evolve.css', 'all', PHP_INT_MAX);
        $this->context->controller->addJS($this->_path.'views/js/evolve.js');
        Media::addJsDef(array('evolveHotelBrand' => array(
            'name' => 'Evolve Hotel',
            'logo' => $this->_path.'views/img/evolve-hotel.svg',
            'mark' => $this->_path.'views/img/evolve-mark.svg',
        )));
    }
}
