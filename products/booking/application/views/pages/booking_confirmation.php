<?php extend('layouts/message_layout'); ?>

<?php section('content'); ?>

<div class="d-flex align-items-center justify-content-center min-vh-100-">
    <div class="text-center py-4 px-3">
        <div class="d-flex align-items-center justify-content-center rounded-circle bg-success bg-opacity-10 mx-auto mb-4" style="width: 100px; height: 100px;">
            <i class="fas fa-calendar-check fa-3x text-success"></i>
        </div>

        <h3 class="text-success fw-semibold mb-4"><?= lang('appointment_registered') ?></h3>

        <?php component('booking_summary', vars('booking_summary')); ?>

        <div class="d-flex flex-wrap gap-2 justify-content-center mt-4">
            <?php if (vars('can_change')): ?>
                <a href="<?= site_url('booking/reschedule/' . rawurlencode(vars('booking_summary')['appointment']['hash'])) ?>" class="btn btn-primary">
                    <?= lang('reschedule_or_cancel_appointment') ?>
                </a>
            <?php endif; ?>
            <a href="<?= site_url() ?>" class="btn btn-outline-secondary"><?= lang('go_to_booking_page') ?></a>

            <?php if (vars('display_add_to_google_calendar') === '1'): ?>
            <a href="<?= vars(
                'add_to_google_url',
            ) ?>" id="add-to-google-calendar" class="btn btn-outline-primary px-4 py-2" target="_blank">
                <i class="fab fa-google me-2"></i>
                <?= lang('add_to_google_calendar') ?>
            </a>
            <?php endif; ?>
        </div>
    </div>
</div>

<?php end_section('content'); ?>

<?php section('scripts'); ?>

<?php component('google_analytics_script', ['google_analytics_code' => vars('google_analytics_code')]); ?>
<?php component('matomo_analytics_script', [
    'matomo_analytics_url' => vars('matomo_analytics_url'),
    'matomo_analytics_site_id' => vars('matomo_analytics_site_id'),
]); ?>

<?php end_section('scripts'); ?>
