<?php

declare(strict_types=1);

namespace Drupal\evolve_aquaculture;

/**
 * Pure batch rules and exact fixed-point accounting (grams, kobo).
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
final class Ledger {

  public const MAX = 1000000000000;
  public const MAX_FISH = 1000000;
  public const ACTIONS = ['feed', 'sample', 'mortality', 'water', 'harvest'];

  public static function reference(mixed $value, string $label = 'Reference'): string {
    if (!is_string($value)) {
      throw new \DomainException("$label is required.");
    }
    $value = trim($value);
    if ($value === '' || strlen($value) > 140 || preg_match('/[\x00-\x1F\x7F]/', $value)) {
      throw new \DomainException("$label must contain 1–140 single-line bytes.");
    }
    return $value;
  }

  public static function integer(mixed $value, string $label, int $min = 0, int $max = self::MAX): int {
    if ((!is_string($value) && !is_int($value)) || !preg_match('/^[0-9]{1,13}$/D', (string) $value)) {
      throw new \DomainException("$label must be a whole number.");
    }
    $number = (int) $value;
    if ($number < $min || $number > $max) {
      throw new \DomainException("$label is outside the supported range.");
    }
    return $number;
  }

  /**
   * Strict decimal input; no floating-point arithmetic for amounts or weights.
   */
  public static function fixed(mixed $value, int $places, string $label, int $min = 0, int $max = self::MAX): int {
    if ($places < 0 || $places > 3 || (!is_string($value) && !is_int($value))) {
      throw new \DomainException("$label must be a decimal number.");
    }
    $pattern = $places ? '/^([0-9]{1,13})(?:\.([0-9]{1,' . $places . '}))?$/D' : '/^([0-9]{1,13})$/D';
    if (!preg_match($pattern, trim((string) $value), $m)) {
      throw new \DomainException("$label accepts at most $places decimal places.");
    }
    $scale = 10 ** $places;
    $whole = self::integer($m[1], $label, 0, intdiv($max, $scale));
    $fraction = (int) str_pad($m[2] ?? '', $places, '0');
    return self::integer($whole * $scale + $fraction, $label, $min, $max);
  }

  public static function formatFixed(int $number, int $places): string {
    $scale = 10 ** $places;
    return intdiv($number, $scale) . ($places ? '.' . str_pad((string) ($number % $scale), $places, '0', STR_PAD_LEFT) : '');
  }

  public static function limits(array $input): array {
    // User-defined operational flags, not universal biological safety limits.
    $limits = [
      'do_min' => self::fixed($input['do_min'] ?? NULL, 2, 'Minimum dissolved oxygen', 0, 3000),
      'ph_min' => self::fixed($input['ph_min'] ?? NULL, 2, 'Minimum pH', 0, 1400),
      'ph_max' => self::fixed($input['ph_max'] ?? NULL, 2, 'Maximum pH', 0, 1400),
      'tan_max' => self::fixed($input['tan_max'] ?? NULL, 3, 'Maximum total ammonia nitrogen', 0, 100000),
      'temp_min' => self::fixed($input['temp_min'] ?? NULL, 2, 'Minimum temperature', 0, 6000),
      'temp_max' => self::fixed($input['temp_max'] ?? NULL, 2, 'Maximum temperature', 0, 6000),
    ];
    if ($limits['ph_min'] >= $limits['ph_max'] || $limits['temp_min'] >= $limits['temp_max']) {
      throw new \DomainException('Lower limits must be below upper limits.');
    }
    return $limits;
  }

  public static function open(array $input): array {
    $species = $input['species'] ?? NULL;
    if (!in_array($species, ['Catfish', 'Tilapia', 'Other'], TRUE)) {
      throw new \DomainException('Choose a supported species category.');
    }
    $count = self::integer($input['count'] ?? NULL, 'Initial fish count', 1, self::MAX_FISH);
    $biomass = self::fixed($input['biomass_kg'] ?? NULL, 3, 'Opening biomass (kg)', 1);
    return [
      'name' => self::reference($input['name'] ?? NULL, 'Batch name'),
      'species' => $species,
      'initial_count' => $count, 'live_count' => $count,
      'initial_biomass_g' => $biomass, 'biomass_g' => $biomass,
      'feed_g' => 0, 'mortality_count' => 0, 'mortality_g' => 0,
      'harvest_count' => 0, 'harvest_g' => 0,
      'feed_cost_kobo' => 0, 'harvest_value_kobo' => 0,
      'revision' => 0, 'status' => 'Active',
      'limits_json' => json_encode(self::limits($input), JSON_THROW_ON_ERROR),
      'water_flags_json' => '[]', 'water_at' => 0,
    ];
  }

  public static function apply(array $state, string $action, array $input, int $time): array {
    if ($state['status'] !== 'Active' || (int) $state['live_count'] <= 0) {
      throw new \DomainException('This fish batch is closed.');
    }
    if (!in_array($action, self::ACTIONS, TRUE)) {
      throw new \DomainException('Unknown operation.');
    }
    $count = (int) $state['live_count'];
    $biomass = (int) $state['biomass_g'];
    $patch = [];
    $event = [];
    switch ($action) {
      case 'feed':
        $grams = self::fixed($input['weight_kg'] ?? NULL, 3, 'Feed weight (kg)', 1);
        $cost = self::fixed($input['amount_ngn'] ?? NULL, 2, 'Feed cost (NGN)');
        $patch = ['feed_g' => self::integer((int) $state['feed_g'] + $grams, 'Cumulative feed'),
          'feed_cost_kobo' => self::integer((int) $state['feed_cost_kobo'] + $cost, 'Cumulative feed cost')];
        $event = ['feed_g' => $grams, 'feed_cost_kobo' => $cost];
        break;

      case 'sample':
        $average = self::integer($input['average_g'] ?? NULL, 'Sample mean fish weight (g)', 1, 1000000);
        $size = self::integer($input['sample_count'] ?? NULL, 'Sample size', 1, $count);
        $patch = ['biomass_g' => self::integer($average * $count, 'Estimated batch biomass', 1)];
        $event = ['sample_count' => $size, 'average_g' => $average, 'estimated_biomass_g' => $patch['biomass_g']];
        break;

      case 'mortality':
      case 'harvest':
        $removed = self::integer($input['removed_count'] ?? NULL, 'Removed fish', 1, $count);
        $grams = self::fixed($input['weight_kg'] ?? NULL, 3, 'Removed biomass (kg)', 1, $biomass);
        $remaining = $count - $removed;
        $balance = $biomass - $grams;
        if (($remaining === 0 && $balance !== 0) || ($remaining > 0 && $balance <= 0)) {
          throw new \DomainException('Removed weight conflicts with estimated biomass. Record a new weight sample first.');
        }
        $patch = [
          'live_count' => $remaining, 'biomass_g' => $balance,
          $action . '_count' => (int) $state[$action . '_count'] + $removed,
          $action . '_g' => self::integer((int) $state[$action . '_g'] + $grams, 'Cumulative removed biomass'),
          'status' => $remaining === 0 ? 'Closed' : 'Active',
        ];
        $event = ['removed_count' => $removed, 'removed_biomass_g' => $grams];
        if ($action === 'harvest') {
          $amount = self::fixed($input['amount_ngn'] ?? NULL, 2, 'Recorded harvest value (NGN)');
          $patch['harvest_value_kobo'] = self::integer((int) $state['harvest_value_kobo'] + $amount, 'Cumulative harvest value');
          $event['harvest_value_kobo'] = $amount;
        }
        break;

      case 'water':
        $values = [
          'do' => self::fixed($input['do'] ?? NULL, 2, 'Dissolved oxygen (mg/L)', 0, 3000),
          'ph' => self::fixed($input['ph'] ?? NULL, 2, 'pH', 0, 1400),
          'tan' => self::fixed($input['tan'] ?? NULL, 3, 'Total ammonia nitrogen (mg/L)', 0, 100000),
          'temp' => self::fixed($input['temp'] ?? NULL, 2, 'Water temperature (°C)', 0, 6000),
        ];
        $limits = json_decode($state['limits_json'], TRUE, 512, JSON_THROW_ON_ERROR);
        $flags = [];
        if ($values['do'] < $limits['do_min']) $flags[] = 'Dissolved oxygen below configured minimum';
        if ($values['ph'] < $limits['ph_min'] || $values['ph'] > $limits['ph_max']) $flags[] = 'pH outside configured range';
        if ($values['tan'] > $limits['tan_max']) $flags[] = 'Total ammonia nitrogen above configured maximum';
        if ($values['temp'] < $limits['temp_min'] || $values['temp'] > $limits['temp_max']) $flags[] = 'Temperature outside configured range';
        $patch = ['water_flags_json' => json_encode($flags, JSON_THROW_ON_ERROR), 'water_at' => $time];
        $event = ['measurements_fixed' => $values, 'flags' => $flags];
        break;
    }
    $patch['revision'] = self::integer((int) $state['revision'] + 1, 'Revision', 1, 2147483646);
    return ['patch' => $patch, 'event' => $event];
  }

  public static function metrics(array $state): array {
    $initial = (int) $state['initial_count'];
    $gain = (int) $state['biomass_g'] + (int) $state['harvest_g'] - (int) $state['initial_biomass_g'];
    return [
      'survival_percent' => $initial ? round(100 * ($initial - (int) $state['mortality_count']) / $initial, 2) : NULL,
      // Apparent FCR excludes dead biomass from gain. Harvested biomass is
      // included; sample estimates make this an operational estimate only.
      'apparent_fcr' => $gain > 0 && (int) $state['feed_g'] > 0 ? round((int) $state['feed_g'] / $gain, 2) : NULL,
      'net_live_and_harvest_gain_g' => $gain,
    ];
  }

}
