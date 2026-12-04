<?php
/**
 * Copyright (c) 2026 Evolve. SPDX-License-Identifier: OSL-3.0
 * Only Evolve's append-only turnover events are written. QloApps owns bookings,
 * room availability, check-in/check-out, refunds and billing.
 */
if (!defined('_PS_VERSION_')) {
    exit;
}

final class EvolveHotelOperationsStore
{
    const LIMIT = 200;
    const STARTED = 1;
    const CLEANED = 2;
    const INSPECTED = 3;

    private $db;
    private $hotels;
    private $shops;

    public function __construct($db, array $hotelIds, array $shopIds)
    {
        $this->db = $db;
        $this->hotels = self::positiveIds($hotelIds);
        $this->shops = self::positiveIds($shopIds);
    }

    public static function positiveIds(array $ids)
    {
        $valid = array();
        foreach ($ids as $id) {
            if ((is_int($id) || is_string($id)) && ctype_digit((string) $id)
                && (int) $id > 0 && (int) $id <= 2147483647) {
                $valid[] = (int) $id;
            }
        }
        return array_values(array_unique($valid));
    }

    public static function day($value)
    {
        if (!is_string($value) || !preg_match('/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/D', $value)) {
            throw new InvalidArgumentException('Choose a valid date.');
        }
        $date = DateTimeImmutable::createFromFormat('!Y-m-d', $value);
        if (!$date || $date->format('Y-m-d') !== $value || $value < '2000-01-01' || $value > '2099-12-31') {
            throw new InvalidArgumentException('Choose a valid date between 2000 and 2099.');
        }
        return $date;
    }

    public static function nextStage($current)
    {
        if (!in_array($current, array(0, self::STARTED, self::CLEANED), true)) {
            return null;
        }
        return $current + 1;
    }

    public static function schemaSql()
    {
        return 'CREATE TABLE IF NOT EXISTS `'._DB_PREFIX_.'evolve_turnover_event` (
            `id_event` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
            `id_history` INT UNSIGNED NOT NULL,
            `stage` TINYINT UNSIGNED NOT NULL,
            `id_employee` INT UNSIGNED NOT NULL,
            `recorded_at` DATETIME NOT NULL,
            PRIMARY KEY (`id_event`),
            UNIQUE KEY `checkout_stage` (`id_history`, `stage`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4';
    }

    private function scope($hotel)
    {
        if (!is_int($hotel) || !in_array($hotel, $this->hotels, true) || !$this->shops) {
            throw new DomainException('Hotel or shop access denied.');
        }
        return ' b.id_hotel = '.$hotel.' AND o.id_shop IN ('.implode(',', $this->shops).')';
    }

    private function bookingFrom()
    {
        return ' FROM `'._DB_PREFIX_.'htl_booking_detail` b
            INNER JOIN `'._DB_PREFIX_.'orders` o ON o.id_order = b.id_order ';
    }

    private function refundFilter()
    {
        return ' AND b.id NOT IN ('.OrderReturn::getRefundedBookingIdsSubquery().')';
    }

    private function take($sql)
    {
        // Do not serve cached results in a live operations board.
        $rows = $this->db->executeS($sql.' LIMIT '.(self::LIMIT + 1), true, false);
        if (!is_array($rows)) {
            throw new RuntimeException('Operations query failed.');
        }
        return array('rows' => array_slice($rows, 0, self::LIMIT), 'partial' => count($rows) > self::LIMIT);
    }

    public function arrivals($hotel, $day)
    {
        $start = self::day($day);
        $end = $start->modify('+1 day')->format('Y-m-d');
        return $this->take('SELECT b.id AS booking_id, b.id_order, b.room_num, b.room_type_name, b.date_from, b.date_to'
            .$this->bookingFrom().' WHERE '.$this->scope($hotel)
            .' AND b.id_status = '.(int) HotelBookingDetail::STATUS_ASSIGNED
            .' AND b.date_from < "'.$end.'" AND b.date_to > "'.$day.'"'
            .$this->refundFilter()
            .' ORDER BY b.date_from, b.id');
    }

    public function departures($hotel, $day)
    {
        $end = self::day($day)->modify('+1 day')->format('Y-m-d');
        return $this->take('SELECT b.id AS booking_id, b.id_order, b.room_num, b.room_type_name, b.date_from, b.date_to'
            .$this->bookingFrom().' WHERE '.$this->scope($hotel)
            .' AND b.id_status = '.(int) HotelBookingDetail::STATUS_CHECKED_IN
            .' AND b.date_to < "'.$end.'"'
            .$this->refundFilter()
            .' ORDER BY b.date_to, b.id');
    }

    private function turnoverFrom()
    {
        $events = '`'._DB_PREFIX_.'evolve_turnover_event`';
        return $this->bookingFrom()
            .' INNER JOIN `'._DB_PREFIX_.'htl_booking_status_history` h ON h.id_htl_booking = b.id
            INNER JOIN `'._DB_PREFIX_.'htl_room_information` r ON r.id = b.id_room AND r.id_hotel = b.id_hotel
            LEFT JOIN '.$events.' s1 ON s1.id_history = h.id_booking_status_history AND s1.stage = 1
            LEFT JOIN '.$events.' s2 ON s2.id_history = h.id_booking_status_history AND s2.stage = 2
            LEFT JOIN '.$events.' s3 ON s3.id_history = h.id_booking_status_history AND s3.stage = 3 ';
    }

    private function currentCheckout()
    {
        $history = '`'._DB_PREFIX_.'htl_booking_status_history`';
        return ' AND b.id_status = '.(int) HotelBookingDetail::STATUS_CHECKED_OUT
            .' AND h.id_status_to = '.(int) HotelBookingDetail::STATUS_CHECKED_OUT
            .' AND h.id_booking_status_history = (SELECT MAX(last_h.id_booking_status_history) FROM '.$history
            .' last_h WHERE last_h.id_htl_booking = b.id)'
            .' AND b.id_room > 0';
    }

    private function notOccupiedOrSuperseded()
    {
        $bookings = '`'._DB_PREFIX_.'htl_booking_detail`';
        $history = '`'._DB_PREFIX_.'htl_booking_status_history`';
        // Conservative room-level guard. Do not disclose other guests/orders.
        return ' r.id_status = '.(int) HotelRoomInformation::STATUS_ACTIVE
            .' AND NOT EXISTS (SELECT 1 FROM '.$bookings.' occupied
                WHERE occupied.id_room = b.id_room AND occupied.id_hotel = b.id_hotel
                AND occupied.id_status = '.(int) HotelBookingDetail::STATUS_CHECKED_IN.')'
            .' AND NOT EXISTS (SELECT 1 FROM '.$history.' later
                INNER JOIN '.$bookings.' newer ON newer.id = later.id_htl_booking
                WHERE newer.id_room = b.id_room AND newer.id_hotel = b.id_hotel
                AND later.id_booking_status_history > h.id_booking_status_history
                AND later.id_status_to IN ('.(int) HotelBookingDetail::STATUS_CHECKED_IN.', '.(int) HotelBookingDetail::STATUS_CHECKED_OUT.'))';
    }

    public function turnovers($hotel, $day)
    {
        $end = self::day($day)->modify('+1 day')->format('Y-m-d');
        $sql = 'SELECT b.id AS booking_id, b.id_order, b.room_num, b.room_type_name,
            h.id_booking_status_history AS history_id, h.date_add AS checkout_event_at,
            CASE WHEN s3.id_event IS NOT NULL THEN 3 WHEN s2.id_event IS NOT NULL THEN 2
                 WHEN s1.id_event IS NOT NULL THEN 1 ELSE 0 END AS stage,
            s1.id_employee AS started_by, s1.recorded_at AS started_at,
            s2.id_employee AS cleaned_by, s2.recorded_at AS cleaned_at,
            s3.id_employee AS inspected_by, s3.recorded_at AS inspected_at,
            CASE WHEN ('.$this->notOccupiedOrSuperseded().') THEN 1 ELSE 0 END AS actionable'
            .$this->turnoverFrom().' WHERE '.$this->scope($hotel).$this->currentCheckout()
            .' AND h.date_add < "'.$end.'" AND (s3.id_event IS NULL OR h.date_add >= "'.$day.'")'
            // Prioritize actionable unfinished tasks, then blocked tasks, then inspected.
            .' ORDER BY (s3.id_event IS NOT NULL), actionable DESC, h.date_add, h.id_booking_status_history';
        return $this->take($sql);
    }

    public function advance($hotel, $historyId, $expectedStage, $employee)
    {
        if (!is_int($historyId) || $historyId < 1 || !is_int($employee) || $employee < 1
            || ($stage = self::nextStage($expectedStage)) === null) {
            throw new InvalidArgumentException('Invalid turnover action.');
        }
        $scope = $this->scope($hotel);
        // Validate the current stage and native booking state in the same statement as the write.
        // The unique checkout/stage key prevents duplicate submissions and preserves each actor.
        $conditions = array(
            0 => 's1.id_event IS NULL AND s2.id_event IS NULL AND s3.id_event IS NULL',
            1 => 's1.id_event IS NOT NULL AND s2.id_event IS NULL AND s3.id_event IS NULL',
            2 => 's1.id_event IS NOT NULL AND s2.id_event IS NOT NULL AND s3.id_event IS NULL',
        );
        $sql = 'INSERT INTO `'._DB_PREFIX_.'evolve_turnover_event` (id_history, stage, id_employee, recorded_at)
            SELECT h.id_booking_status_history, '.$stage.', '.$employee.', CURRENT_TIMESTAMP'
            .$this->turnoverFrom().' WHERE '.$scope.$this->currentCheckout()
            .' AND h.id_booking_status_history = '.$historyId
            .' AND h.date_add <= CURRENT_TIMESTAMP AND ('.$this->notOccupiedOrSuperseded().')'
            .' AND '.$conditions[$expectedStage];
        if (!$this->db->execute($sql, false)) {
            throw new RuntimeException('Unable to save turnover event.');
        }
        return (int) $this->db->Affected_Rows() === 1;
    }
}
