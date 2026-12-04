<?php
/**
 * Copyright (c) 2026 Evolve. SPDX-License-Identifier: OSL-3.0
 */
if (!defined('_PS_VERSION_')) {
    exit;
}
require_once dirname(__DIR__, 2).'/classes/EvolveHotelOperationsStore.php';

class AdminEvolveHotelOperationsController extends ModuleAdminController
{
    public function __construct()
    {
        $this->bootstrap = true;
        parent::__construct();
    }

    private function allowed()
    {
        $employee = $this->context->employee;
        return $employee && $employee->isLoggedBack() && $this->viewAccess() && $this->module->active;
    }

    private function canAdvance()
    {
        return $this->allowed() && isset($this->tabAccess['edit']) && (int) $this->tabAccess['edit'] === 1;
    }

    private function scopeData()
    {
        // Native hotel profile grants apply even to the default administrator.
        $employee = $this->context->employee;
        $hotels = HotelBranchInformation::getProfileAccessedHotels((int) $employee->id_profile, 1, 0);
        $hotelNames = array();
        foreach (is_array($hotels) ? $hotels : array() as $hotel) {
            if ((int) $hotel['active'] === 1 && (int) $hotel['id_hotel'] > 0) {
                $hotelNames[(int) $hotel['id_hotel']] = $hotel['hotel_name'];
            }
        }
        $shops = array();
        foreach (Shop::getContextListShopID() as $shop) {
            if ($employee->hasAuthOnShop((int) $shop)) {
                $shops[] = (int) $shop;
            }
        }
        return array($hotelNames, $shops);
    }

    private function requestId($value)
    {
        $ids = EvolveHotelOperationsStore::positiveIds(array($value));
        if (!$ids) {
            throw new InvalidArgumentException('Choose a valid record.');
        }
        return $ids[0];
    }

    private function selected(array $hotels, $raw)
    {
        if ($raw === null || $raw === false || $raw === '') {
            return $hotels ? (int) array_key_first($hotels) : 0;
        }
        $id = $this->requestId($raw);
        if (!array_key_exists($id, $hotels)) {
            throw new DomainException('Hotel access denied.');
        }
        return $id;
    }

    public function postProcess()
    {
        // No generic CRUD actions or GET mutations on this page.
        if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
            return;
        }
        if (!$this->canAdvance() || !isset($_POST['token']) || !is_string($_POST['token'])
            || !hash_equals((string) $this->token, $_POST['token']) || !isset($_POST['evolve_advance'])) {
            $this->errors[] = $this->l('Permission denied or invalid request token.');
            return;
        }
        try {
            list($hotels, $shops) = $this->scopeData();
            $hotel = $this->selected($hotels, $_POST['hotel'] ?? null);
            $history = $this->requestId($_POST['history'] ?? null);
            $stage = $_POST['stage'] ?? null;
            if (!is_string($stage) || !in_array($stage, array('0', '1', '2'), true)) {
                throw new InvalidArgumentException('Invalid stage.');
            }
            $day = EvolveHotelOperationsStore::day($_POST['day'] ?? null)->format('Y-m-d');
            $store = new EvolveHotelOperationsStore(Db::getInstance(), array_keys($hotels), $shops);
            if (!$store->advance($hotel, $history, (int) $stage, (int) $this->context->employee->id)) {
                $this->errors[] = $this->l('This turnover is no longer actionable or another employee updated it. Refresh the board.');
                return;
            }
            Tools::redirectAdmin($this->context->link->getAdminLink('AdminEvolveHotelOperations')
                .'&hotel='.$hotel.'&day='.rawurlencode($day).'&saved=1');
        } catch (Throwable $error) {
            // Do not expose database internals or cross-property information.
            $this->errors[] = $this->l('Unable to update turnover. Check access, refresh the board and try again.');
        }
    }

    public function initContent()
    {
        $this->display = 'view';
        $this->toolbar_title = $this->l('Hotel Operations');
        parent::initContent();
    }

    public function initToolbar()
    {
        $this->toolbar_btn = array();
    }

    private function esc($value)
    {
        return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    }

    private function panel($title, $description, array $data, array $headers, callable $rowRenderer)
    {
        $html = '<section class="panel"><h3>'.$this->esc($title).'</h3><p class="text-muted">'
            .$this->esc($description).'</p>';
        if ($data['partial']) {
            $html .= '<p class="alert alert-warning">Showing the first 200 records; more exist.</p>';
        }
        if (!$data['rows']) {
            return $html.'<p>No matching records.</p></section>';
        }
        $html .= '<div class="table-responsive"><table class="table"><thead><tr>';
        foreach ($headers as $header) {
            $html .= '<th>'.$this->esc($header).'</th>';
        }
        $html .= '</tr></thead><tbody>';
        foreach ($data['rows'] as $row) {
            $html .= '<tr>';
            foreach ($rowRenderer($row) as $cell) {
                $html .= '<td>'.$cell.'</td>';
            }
            $html .= '</tr>';
        }
        return $html.'</tbody></table></div></section>';
    }

    private function bookingCells($row)
    {
        return array_map(array($this, 'esc'), array(
            '#'.$row['id_order'], $row['room_num'], $row['room_type_name'], $row['date_from'], $row['date_to'],
        ));
    }

    private function turnoverCells($row, $hotel, $day, $url)
    {
        $stage = (int) $row['stage'];
        $labels = array('Pending cleaning', 'Cleaning in progress', 'Cleaned — inspect', 'Inspected');
        $actions = array('Start cleaning', 'Mark cleaned', 'Confirm inspection');
        $blocked = !(int) $row['actionable'];
        $history = '';
        foreach (array('started' => 'Started', 'cleaned' => 'Cleaned', 'inspected' => 'Inspected') as $key => $label) {
            if ($row[$key.'_at']) {
                $history .= '<div>'.$this->esc($label.' by employee #'.$row[$key.'_by'].' at '.$row[$key.'_at']).'</div>';
            }
        }
        $button = '—';
        if ($stage < 3 && $blocked) {
            $button = 'Blocked: room inactive, occupied or superseded';
        } elseif ($stage < 3 && $this->canAdvance()) {
            $button = '<form method="post" action="'.$this->esc($url).'">'
                .'<input type="hidden" name="token" value="'.$this->esc($this->token).'">'
                .'<input type="hidden" name="hotel" value="'.(int) $hotel.'">'
                .'<input type="hidden" name="day" value="'.$this->esc($day).'">'
                .'<input type="hidden" name="history" value="'.(int) $row['history_id'].'">'
                .'<input type="hidden" name="stage" value="'.$stage.'">'
                .'<button type="submit" name="evolve_advance" value="1" class="btn btn-default">'
                .$this->esc($actions[$stage]).'</button></form>';
        }
        return array(
            $this->esc($row['room_num']), $this->esc($row['room_type_name']),
            $this->esc('#'.$row['id_order']), $this->esc($row['checkout_event_at']),
            $this->esc($labels[$stage] ?? 'Unknown'), $history ?: '—', $button,
        );
    }

    public function renderView()
    {
        if (!$this->allowed()) {
            return '<p class="alert alert-danger">Hotel Operations access denied.</p>';
        }
        try {
            list($hotels, $shops) = $this->scopeData();
            if (!$hotels || !$shops) {
                return '<p class="alert alert-warning">No active hotels or authorized shops are available to your profile.</p>';
            }
            $hotel = $this->selected($hotels, Tools::getValue('hotel', null));
            $day = EvolveHotelOperationsStore::day(Tools::getValue('day', date('Y-m-d')))->format('Y-m-d');
            $store = new EvolveHotelOperationsStore(Db::getInstance(), array_keys($hotels), $shops);
            $url = $this->context->link->getAdminLink('AdminEvolveHotelOperations');
            $html = '<section class="panel"><h2>Evolve Hotel Operations</h2>'
                .'<p>Reception and housekeeping handover. Native reservations and billing remain authoritative.</p>'
                .'<form method="get" action="index.php" class="form-inline">'
                .'<input type="hidden" name="controller" value="AdminEvolveHotelOperations">'
                .'<input type="hidden" name="token" value="'.$this->esc($this->token).'">'
                .'<label for="evolve-hotel">Property</label> <select class="form-control" name="hotel" id="evolve-hotel">';
            foreach ($hotels as $id => $name) {
                $html .= '<option value="'.(int) $id.'"'.($id === $hotel ? ' selected' : '').'>'.$this->esc($name).'</option>';
            }
            $html .= '</select> <label for="evolve-day">Business date</label> <input type="date" id="evolve-day" class="form-control" name="day" value="'
                .$this->esc($day).'" required> <button type="submit" class="btn btn-primary">Refresh board</button></form></section>';
            $headings = array('Order', 'Room', 'Room type', 'Scheduled arrival', 'Scheduled departure');
            $html .= $this->panel('Arrivals awaiting reception', 'Assigned stays overlapping this date that have not checked in; includes overdue arrivals.', $store->arrivals($hotel, $day), $headings, array($this, 'bookingCells'));
            $html .= $this->panel('Departures due', 'Currently checked-in stays scheduled to depart by the end of the selected date, including overdue departures.', $store->departures($hotel, $day), $headings, array($this, 'bookingCells'));
            $html .= $this->panel('Room turnover and inspection', 'Current checked-out bookings with native status-history events, including unfinished older work. Inspection records completion of this task only; it does not release or reserve rooms.',
                $store->turnovers($hotel, $day), array('Room', 'Room type', 'Order', 'Checkout event', 'Task state', 'Audit trail', 'Next action'),
                function ($row) use ($hotel, $day, $url) { return $this->turnoverCells($row, $hotel, $day, $url); });
            return $html;
        } catch (Throwable $error) {
            return '<p class="alert alert-danger">Unable to load operations. Check the filters, permissions and module setup.</p>';
        }
    }
}
