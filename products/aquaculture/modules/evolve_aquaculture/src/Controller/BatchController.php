<?php

declare(strict_types=1);

namespace Drupal\evolve_aquaculture\Controller;

use Drupal\Core\Controller\ControllerBase;
use Drupal\Core\Link;
use Drupal\Core\Url;
use Drupal\evolve_aquaculture\BatchRepository;
use Drupal\evolve_aquaculture\Ledger;
use Symfony\Component\DependencyInjection\ContainerInterface;
use Symfony\Component\HttpFoundation\Request;

/**
 * FarmOS-compatible administrative pages. User-controlled data is escaped.
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
final class BatchController extends ControllerBase {

  public function __construct(private readonly BatchRepository $repository) {}

  public static function create(ContainerInterface $container) {
    return new static($container->get('evolve_aquaculture.repository'));
  }

  private function plain(mixed $value): array {
    return ['#plain_text' => (string) $value];
  }

  private function tableRows(array $rows): array {
    return array_map(fn($row) => array_map(
      fn($cell) => isset($cell['#plain_text']) ? ['data' => $cell] : $cell,
      $row
    ), $rows);
  }

  private function routeLink(string $label, string $route, array $params = [], array $query = []): array {
    return Link::fromTextAndUrl($label, Url::fromRoute($route, $params, ['query' => $query]))->toRenderable();
  }

  private function cursor(Request $request, string $key, int $default): int {
    $raw = $request->query->get($key, (string) $default);
    try {
      return Ledger::integer($raw, 'Cursor', 0, 2147483647);
    }
    catch (\DomainException) {
      return $default;
    }
  }

  public function listing(Request $request): array {
    $page = $this->repository->list($this->cursor($request, 'after', 0));
    $build = [
      '#cache' => ['max-age' => 0],
      'intro' => ['#markup' => $this->t('Manage catfish and tilapia batches, feed, water observations, mortality and harvest. Records are linked to native farmOS assets.')],
    ];
    if ($this->currentUser()->hasPermission('administer evolve aquaculture')) {
      $build['add'] = $this->routeLink('Register fish batch', 'evolve_aquaculture.add');
      $build['add']['#attributes']['class'][] = 'button button--primary';
    }
    $rows = [];
    foreach ($page['rows'] as $row) {
      $flags = json_decode($row['water_flags_json'], TRUE, 512, JSON_THROW_ON_ERROR);
      $rows[] = [
        ['data' => $this->routeLink($row['name'], 'evolve_aquaculture.detail', ['batch' => $row['id']])],
        $this->plain($row['species']), $this->plain($row['status']),
        $this->plain($row['live_count']),
        $this->plain(Ledger::formatFixed((int) $row['biomass_g'], 3)),
        $this->plain($row['water_at'] ? count($flags) . ' flags' : 'Not measured'),
      ];
    }
    $build['table'] = [
      '#type' => 'table',
      '#header' => ['Batch', 'Species', 'Status', 'Live fish', 'Estimated biomass (kg)', 'Latest water check'],
      '#rows' => $this->tableRows($rows), '#empty' => $this->t('No accessible batches on this page.'),
    ];
    if ($page['cursor'] !== NULL) {
      $build['next'] = $this->routeLink('Next page', 'evolve_aquaculture.batches', [], ['after' => $page['cursor']]);
    }
    return $build;
  }

  private function kg(mixed $grams): string {
    return Ledger::formatFixed((int) $grams, 3) . ' kg';
  }

  private function ngn(mixed $kobo): string {
    return 'NGN ' . Ledger::formatFixed((int) $kobo, 2);
  }

  private function eventDescription(array $event): string {
    $p = json_decode($event['payload_json'], TRUE, 512, JSON_THROW_ON_ERROR);
    return match ($event['action']) {
      'stock' => $p['initial_count'] . ' fish; opening biomass ' . $this->kg($p['initial_biomass_g']),
      'feed' => $this->kg($p['feed_g']) . '; recorded cost ' . $this->ngn($p['feed_cost_kobo']),
      'sample' => $p['sample_count'] . ' sampled; mean ' . $p['average_g'] . ' g; estimate ' . $this->kg($p['estimated_biomass_g']),
      'mortality' => $p['removed_count'] . ' losses; biomass ' . $this->kg($p['removed_biomass_g']),
      'harvest' => $p['removed_count'] . ' harvested; ' . $this->kg($p['removed_biomass_g']) . '; recorded value ' . $this->ngn($p['harvest_value_kobo']),
      'water' => 'DO ' . Ledger::formatFixed($p['measurements_fixed']['do'], 2) . ' mg/L; pH ' .
        Ledger::formatFixed($p['measurements_fixed']['ph'], 2) . '; TAN ' .
        Ledger::formatFixed($p['measurements_fixed']['tan'], 3) . ' mg/L; ' .
        Ledger::formatFixed($p['measurements_fixed']['temp'], 2) . ' °C; ' .
        ($p['flags'] ? implode('; ', $p['flags']) : 'Within configured limits'),
      default => 'Unknown recorded operation',
    };
  }

  public function detail(string $batch, Request $request): array {
    $id = Ledger::integer($batch, 'Batch ID', 1, 2147483647);
    $row = $this->repository->get($id);
    $metrics = Ledger::metrics($row);
    $build = [
      '#cache' => ['max-age' => 0],
      'back' => $this->routeLink('All fish batches', 'evolve_aquaculture.batches'),
      'title' => ['#type' => 'html_tag', '#tag' => 'h2', '#value' => $row['name']],
      'assets' => [
        '#theme' => 'item_list',
        '#items' => [
          Link::fromTextAndUrl('Pond asset', Url::fromRoute('entity.asset.canonical', ['asset' => $row['pond_id']]))->toRenderable(),
          Link::fromTextAndUrl('Fish-group asset', Url::fromRoute('entity.asset.canonical', ['asset' => $row['animal_id']]))->toRenderable(),
        ],
      ],
    ];
    // #plain_text escapes names independently of the theme.
    $build['title'] = ['#plain_text' => $row['name'], '#prefix' => '<h2>', '#suffix' => '</h2>'];
    if ($this->repository->canRecord($row)) {
      $build['record'] = $this->routeLink('Record operation', 'evolve_aquaculture.record', ['batch' => $id]);
      $build['record']['#attributes']['class'][] = 'button button--primary';
    }
    $summary = [
      'Status' => $row['status'], 'Species' => $row['species'],
      'Initial count' => $row['initial_count'], 'Live fish' => $row['live_count'],
      'Mortality' => $row['mortality_count'], 'Harvested fish' => $row['harvest_count'],
      'Estimated live biomass' => $this->kg($row['biomass_g']),
      'Harvested biomass' => $this->kg($row['harvest_g']),
      'Feed consumed' => $this->kg($row['feed_g']),
      'Recorded feed cost' => $this->ngn($row['feed_cost_kobo']),
      'Recorded harvest value' => $this->ngn($row['harvest_value_kobo']),
      'Survival incl. harvested fish' => $metrics['survival_percent'] === NULL ? '—' : $metrics['survival_percent'] . '%',
      'Apparent FCR (feed / net live + harvest biomass gain)' => $metrics['apparent_fcr'] ?? 'Not available',
    ];
    $rows = [];
    foreach ($summary as $label => $value) {
      $rows[] = [$this->plain($label), $this->plain($value)];
    }
    $build['summary'] = ['#type' => 'table', '#header' => ['Metric', 'Value'], '#rows' => $this->tableRows($rows)];
    $build['note'] = ['#markup' => $this->t('Biomass and FCR are estimates based on samples and recorded removals. Recorded values are not accounting postings or verified payments.')];
    $flags = json_decode($row['water_flags_json'], TRUE, 512, JSON_THROW_ON_ERROR);
    $build['water'] = [
      '#theme' => 'item_list', '#title' => $this->t('Latest water-quality check'),
      '#items' => array_map(fn($value) => $this->plain($value), $row['water_at'] ?
        ($flags ?: ['Within configured operational limits']) : ['No water measurements recorded']),
    ];
    if ($row['water_at']) {
      $build['water_time'] = $this->plain('Last check: ' . \Drupal::service('date.formatter')->format((int) $row['water_at'], 'short'));
    }
    $before = $this->cursor($request, 'before', 2147483647);
    $events = $this->repository->events($id, $before);
    $history = [];
    foreach ($events as $event) {
      $history[] = [
        $this->plain(\Drupal::service('date.formatter')->format((int) $event['recorded_at'], 'short')),
        $this->plain($event['action']), $this->plain($event['reference']),
        $this->plain($this->eventDescription($event)), $this->plain($event['actor_uid']),
      ];
    }
    $build['history'] = [
      '#type' => 'table', '#caption' => $this->t('Batch event history'),
      '#header' => ['Recorded at', 'Action', 'Evidence reference', 'Details', 'Staff UID'],
      '#rows' => $this->tableRows($history),
      '#empty' => $this->t('No events on this page.'),
    ];
    if (count($events) === 100 && (int) end($events)['revision'] > 0) {
      $build['older'] = $this->routeLink('Older entries', 'evolve_aquaculture.detail', ['batch' => $id], ['before' => end($events)['revision']]);
    }
    return $build;
  }

}
