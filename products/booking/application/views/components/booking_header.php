<header id="header" class="p-3 p-md-4 bg-primary text-white">
    <div id="company-name" class="d-flex align-items-center gap-3 mb-3">
        <?php if (vars('company_logo')): ?>
            <img src="<?= e(vars('company_logo')) ?>" alt="" id="company-logo" style="max-width: 6rem; max-height: 3rem;">
        <?php else: ?>
            <i class="fas fa-calendar-check fs-2" aria-hidden="true"></i>
        <?php endif; ?>
        <div>
            <div class="fs-4 fw-semibold"><?= e($company_name) ?></div>
            <div class="display-booking-selection small"><?= lang('service') ?> · <?= lang('provider') ?></div>
        </div>
    </div>

    <ol id="steps" class="list-unstyled d-flex gap-2 m-0">
        <?php foreach (['service', 'time', 'customer_information', 'confirm'] as $index => $label): ?>
            <li id="step-<?= $index + 1 ?>" class="book-step <?= $index === 0 ? 'active-step' : '' ?>"
                <?= $index === 0 ? 'aria-current="step"' : '' ?>>
                <strong><?= $index + 1 ?></strong>
                <span><?= lang($label) ?></span>
            </li>
        <?php endforeach; ?>
    </ol>
</header>
