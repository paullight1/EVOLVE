<?php
/**
 * Copyright (c) 2026 Evolve. SPDX-License-Identifier: OSL-3.0
 * Reception and housekeeping task extension for QloApps 1.8.
 */
if (!defined('_PS_VERSION_')) {
    exit;
}

require_once __DIR__.'/classes/EvolveHotelOperationsStore.php';

class EvolveOperations extends Module
{
    const ADMIN_TAB = 'AdminEvolveHotelOperations';

    public function __construct()
    {
        $this->name = 'evolveoperations';
        $this->tab = 'administration';
        $this->version = '1.0.0';
        $this->author = 'Evolve';
        $this->need_instance = 0;
        $this->bootstrap = true;
        parent::__construct();
        $this->displayName = $this->l('Evolve Hotel Operations');
        $this->description = $this->l('Reception arrival and departure review, housekeeping turnover and inspection log.');
        $this->confirmUninstall = $this->l('The operations menu is removed, but the housekeeping audit records are retained.');
    }

    public function install()
    {
        // Tab::initAccess requires a logged-in employee. Install from back office.
        $employee = Context::getContext()->employee;
        if (!$employee || !$employee->isLoggedBack() || !$employee->isSuperAdmin()
            || !Module::isInstalled('hotelreservationsystem')) {
            $this->_errors[] = $this->l('A logged-in administrator must install this after Hotel Reservation System.');
            return false;
        }
        $existing = (int) Tab::getIdFromClassName(self::ADMIN_TAB);
        if ($existing && (new Tab($existing))->module !== $this->name) {
            return false;
        }
        if (!parent::install()) {
            return false;
        }
        try {
            if (!Db::getInstance()->execute(EvolveHotelOperationsStore::schemaSql()) || !$this->installOperationsTab()) {
                throw new RuntimeException('Operations setup failed.');
            }
            return true;
        } catch (Throwable $error) {
            $this->removeOperationsTab();
            parent::uninstall();
            $this->_errors[] = $this->l('Unable to initialize operations. Check the application database and retry.');
            return false;
        }
    }

    private function installOperationsTab()
    {
        if ($id = (int) Tab::getIdFromClassName(self::ADMIN_TAB)) {
            return (new Tab($id))->module === $this->name;
        }
        $parent = (int) Tab::getIdFromClassName('AdminHotelReservationSystemManagement');
        if (!$parent) {
            return false;
        }
        $tab = new Tab();
        $tab->class_name = self::ADMIN_TAB;
        $tab->id_parent = $parent;
        $tab->module = $this->name;
        $tab->active = 1;
        $tab->name = array();
        foreach (Language::getLanguages(false) as $language) {
            $tab->name[(int) $language['id_lang']] = 'Hotel Operations';
        }
        return $tab->add();
    }

    private function removeOperationsTab()
    {
        if ($id = (int) Tab::getIdFromClassName(self::ADMIN_TAB)) {
            $tab = new Tab($id);
            return $tab->module === $this->name && $tab->delete();
        }
        return true;
    }

    public function uninstall()
    {
        // Do not silently destroy an operational audit trail.
        return $this->removeOperationsTab() && parent::uninstall();
    }
}
