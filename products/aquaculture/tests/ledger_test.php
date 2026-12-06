<?php

declare(strict_types=1);

require __DIR__ . '/../modules/evolve_aquaculture/src/Ledger.php';

use Drupal\evolve_aquaculture\Ledger;

function same(mixed $expected, mixed $actual): void {
  if ($expected !== $actual) {
    throw new RuntimeException('Expected ' . var_export($expected, TRUE) . ', got ' . var_export($actual, TRUE));
  }
}

function reject(callable $fn): void {
  try {
    $fn();
  }
  catch (DomainException) {
    return;
  }
  throw new RuntimeException('Expected DomainException');
}

$input = [
  'name' => 'Pond 1 / batch A', 'species' => 'Catfish',
  'count' => '100', 'biomass_kg' => '10.000',
  'do_min' => '4.00', 'ph_min' => '6.50', 'ph_max' => '8.50',
  'tan_max' => '1.000', 'temp_min' => '24.00', 'temp_max' => '32.00',
];
$initial = Ledger::open($input);
$tests = [];

$tests['stocking'] = function () use ($initial) {
  same(100, $initial['live_count']);
  same(10000, $initial['biomass_g']);
  same('Active', $initial['status']);
};

$tests['fixed-point amounts'] = function () {
  same(12345, Ledger::fixed('123.45', 2, 'NGN'));
  same(1001, Ledger::fixed('1.001', 3, 'kg'));
  same('1.001', Ledger::formatFixed(1001, 3));
  foreach (['1.001', '1e4', '-1', '1,000', '  ', 1.2, TRUE] as $bad) {
    reject(fn() => Ledger::fixed($bad, 2, 'NGN'));
  }
};

$tests['feeding and growth sample'] = function () use ($initial) {
  $state = array_replace($initial, Ledger::apply($initial, 'feed', ['weight_kg' => '20.500', 'amount_ngn' => '1000.25'], 10)['patch']);
  same(20500, $state['feed_g']);
  same(100025, $state['feed_cost_kobo']);
  $state = array_replace($state, Ledger::apply($state, 'sample', ['average_g' => '300', 'sample_count' => '10'], 11)['patch']);
  same(30000, $state['biomass_g']);
  same(1.03, Ledger::metrics($state)['apparent_fcr']);
  same(2, $state['revision']);
};

$tests['mortality and partial harvest'] = function () use ($initial) {
  $state = array_replace($initial, Ledger::apply($initial, 'mortality', ['removed_count' => '2', 'weight_kg' => '0.200'], 20)['patch']);
  same(98, $state['live_count']);
  same(9800, $state['biomass_g']);
  $state = array_replace($state, Ledger::apply($state, 'harvest', ['removed_count' => '20', 'weight_kg' => '2.000', 'amount_ngn' => '7500.50'], 21)['patch']);
  same(78, $state['live_count']);
  same(7800, $state['biomass_g']);
  same(750050, $state['harvest_value_kobo']);
  same(98.0, Ledger::metrics($state)['survival_percent']);
};

$tests['count and biomass cannot go negative'] = function () use ($initial) {
  foreach ([
    ['removed_count' => '101', 'weight_kg' => '1'],
    ['removed_count' => '1', 'weight_kg' => '11'],
    ['removed_count' => '100', 'weight_kg' => '9'],
    ['removed_count' => '1', 'weight_kg' => '10'],
    ['removed_count' => '0', 'weight_kg' => '1'],
  ] as $data) {
    reject(fn() => Ledger::apply($initial, 'mortality', $data, 20));
  }
};

$tests['final harvest closes batch'] = function () use ($initial) {
  $state = array_replace($initial, Ledger::apply($initial, 'harvest', ['removed_count' => '100', 'weight_kg' => '10', 'amount_ngn' => '5000'], 20)['patch']);
  same(0, $state['live_count']);
  same(0, $state['biomass_g']);
  same('Closed', $state['status']);
  reject(fn() => Ledger::apply($state, 'feed', ['weight_kg' => '1', 'amount_ngn' => '1'], 21));
};

$tests['water flags and no false universal thresholds'] = function () use ($initial) {
  $result = Ledger::apply($initial, 'water', ['do' => '3.90', 'ph' => '9.00', 'tan' => '1.001', 'temp' => '33.00'], 50);
  same(4, count($result['event']['flags']));
  same(50, $result['patch']['water_at']);
  $clean = Ledger::apply($initial, 'water', ['do' => '4.00', 'ph' => '6.50', 'tan' => '1.000', 'temp' => '32.00'], 51);
  same([], $clean['event']['flags']);
};

$tests['invalid limits and unsupported measurement'] = function () use ($input, $initial) {
  reject(fn() => Ledger::open(array_replace($input, ['ph_min' => '9'])));
  reject(fn() => Ledger::open(array_replace($input, ['species' => ''])));
  reject(fn() => Ledger::apply($initial, 'water', ['do' => '1', 'ph' => '15', 'tan' => '1', 'temp' => '30'], 1));
  reject(fn() => Ledger::apply($initial, 'sample', ['average_g' => '10', 'sample_count' => '101'], 1));
};

$tests['undefined FCR and input reference'] = function () use ($initial) {
  same(NULL, Ledger::metrics($initial)['apparent_fcr']);
  reject(fn() => Ledger::reference("a\nb"));
  reject(fn() => Ledger::reference(''));
  reject(fn() => Ledger::reference(str_repeat('x', 141)));
};

foreach ($tests as $name => $run) {
  $run();
  echo "PASS $name\n";
}
echo count($tests) . " aquaculture domain tests passed.\n";
