<?php
// Appointment times are stored in the provider's time zone.
$provider_zone = new DateTimeZone($provider['timezone']);
$display_zone = new DateTimeZone($customer['timezone'] ?: $provider['timezone']);
$start = (new DateTimeImmutable($appointment['start_datetime'], $provider_zone))->setTimezone($display_zone);
$end = (new DateTimeImmutable($appointment['end_datetime'], $provider_zone))->setTimezone($display_zone);
?>
<div class="border rounded p-3 text-start bg-body-tertiary">
    <strong class="d-block"><?= e($service_name) ?></strong>
    <span class="d-block"><?= e(trim($provider['first_name'] . ' ' . $provider['last_name'])) ?></span>
    <span><?= e(format_date_time($start)) ?> – <?= e($start->format('Y-m-d') === $end->format('Y-m-d') ? format_time($end) : format_date_time($end)) ?></span>
    <small class="d-block text-body-secondary"><?= e($display_zone->getName()) ?></small>
</div>
