<?php

declare(strict_types=1);

namespace Drupal\evolve_aquaculture;

use Drupal\Component\Datetime\TimeInterface;
use Drupal\Core\Database\Connection;
use Drupal\Core\Entity\EntityTypeManagerInterface;
use Drupal\Core\Session\AccountInterface;
use Symfony\Component\HttpKernel\Exception\AccessDeniedHttpException;
use Symfony\Component\HttpKernel\Exception\NotFoundHttpException;

/**
 * Access-checked Drupal persistence adapter for the batch ledger.
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
final class BatchRepository {

  public function __construct(
    private readonly Connection $database,
    private readonly EntityTypeManagerInterface $entities,
    private readonly AccountInterface $account,
    private readonly TimeInterface $time,
  ) {}

  private function permission(string $permission): void {
    if ($this->account->isAnonymous() || !$this->account->hasPermission('view evolve aquaculture')
      || !$this->account->hasPermission($permission)) {
      throw new AccessDeniedHttpException();
    }
  }

  private function asset(int $id, string $type, bool $write = FALSE, bool $active = FALSE): object {
    $asset = $this->entities->getStorage('asset')->load($id);
    if (!$asset || $asset->bundle() !== $type || !$asset->access('view', $this->account)
      || ($write && !$asset->access('update', $this->account))) {
      throw new AccessDeniedHttpException();
    }
    if ($active && $asset->get('status')->value !== 'active') {
      throw new \DomainException('Select active farmOS assets.');
    }
    return $asset;
  }

  public function canRecord(array $row): bool {
    try {
      $this->permission('record evolve aquaculture');
      $this->asset((int) $row['pond_id'], 'water', TRUE);
      $this->asset((int) $row['animal_id'], 'animal', TRUE);
      return $row['status'] === 'Active';
    }
    catch (AccessDeniedHttpException) {
      return FALSE;
    }
  }

  public function get(int $id): array {
    $this->permission('view evolve aquaculture');
    $row = $this->database->select('evolve_aqua_batch', 'b')->fields('b')
      ->condition('id', $id)->execute()->fetchAssoc();
    if (!$row) {
      throw new NotFoundHttpException();
    }
    $this->asset((int) $row['pond_id'], 'water');
    $this->asset((int) $row['animal_id'], 'animal');
    return $row;
  }

  public function list(int $after = 0): array {
    $this->permission('view evolve aquaculture');
    // Scan a bounded page, then filter by native asset permissions.
    $query = $this->database->select('evolve_aqua_batch', 'b')->fields('b')
      ->condition('id', $after, '>')->orderBy('id')->range(0, 50);
    $visible = [];
    $cursor = NULL;
    $scanned = 0;
    foreach ($query->execute() as $row) {
      $scanned++;
      $row = (array) $row;
      $cursor = (int) $row['id'];
      try {
        $this->asset((int) $row['pond_id'], 'water');
        $this->asset((int) $row['animal_id'], 'animal');
        $visible[] = $row;
      }
      catch (AccessDeniedHttpException) {
        // Do not expose inaccessible batch identities or names.
      }
    }
    return ['rows' => $visible, 'cursor' => $scanned === 50 ? $cursor : NULL];
  }

  public function events(int $id, int $before = 2147483647): array {
    $this->get($id);
    $query = $this->database->select('evolve_aqua_event', 'e')->fields('e')
      ->condition('batch_id', $id)->condition('revision', $before, '<')
      ->orderBy('revision', 'DESC')->range(0, 100);
    $rows = [];
    foreach ($query->execute() as $row) {
      $rows[] = (array) $row;
    }
    return $rows;
  }

  private function event(int $id, int $revision, string $action, string $reference, array $payload, int $now): void {
    $this->database->insert('evolve_aqua_event')->fields([
      'batch_id' => $id, 'revision' => $revision, 'action' => $action,
      'recorded_at' => $now, 'actor_uid' => (int) $this->account->id(),
      'reference' => $reference, 'payload_json' => json_encode($payload, JSON_THROW_ON_ERROR),
    ])->execute();
  }

  public function create(array $input): int {
    $this->permission('administer evolve aquaculture');
    $pond = Ledger::integer($input['pond_id'] ?? NULL, 'Pond asset', 1, 2147483647);
    $animal = Ledger::integer($input['animal_id'] ?? NULL, 'Animal asset', 1, 2147483647);
    $this->asset($pond, 'water', TRUE, TRUE);
    $this->asset($animal, 'animal', TRUE, TRUE);
    $reference = Ledger::reference($input['reference'] ?? NULL);
    $state = Ledger::open($input);
    $now = $this->time->getCurrentTime();
    $transaction = $this->database->startTransaction();
    try {
      $id = (int) $this->database->insert('evolve_aqua_batch')->fields($state + [
        'pond_id' => $pond, 'animal_id' => $animal,
        'opened_at' => $now, 'opened_by' => (int) $this->account->id(),
      ])->execute();
      $this->event($id, 0, 'stock', $reference, [
        'initial_count' => $state['initial_count'],
        'initial_biomass_g' => $state['initial_biomass_g'],
        'limits' => json_decode($state['limits_json'], TRUE, 512, JSON_THROW_ON_ERROR),
      ], $now);
    }
    catch (\Throwable $e) {
      $transaction->rollBack();
      throw $e;
    }
    unset($transaction);
    return $id;
  }

  public function record(int $id, int $expected, string $action, array $input): void {
    $this->permission('record evolve aquaculture');
    $row = $this->get($id);
    $this->asset((int) $row['pond_id'], 'water', TRUE);
    $this->asset((int) $row['animal_id'], 'animal', TRUE);
    if ((int) $row['revision'] !== $expected) {
      throw new \DomainException('Batch changed. Reload before recording another operation.');
    }
    $ref = Ledger::reference($input['reference'] ?? NULL);
    $now = $this->time->getCurrentTime();
    $result = Ledger::apply($row, $action, $input, $now);
    $patch = $result['patch'];
    $transaction = $this->database->startTransaction();
    try {
      // Compare-and-swap prevents two concurrent requests from both updating
      // one revision. Ledger insert and summary update share the transaction.
      $changed = $this->database->update('evolve_aqua_batch')->fields($patch)
        ->condition('id', $id)->condition('revision', $expected)->execute();
      if ($changed !== 1) {
        throw new \DomainException('Batch changed. Reload before recording another operation.');
      }
      $this->event($id, $patch['revision'], $action, $ref, $result['event'], $now);
    }
    catch (\Throwable $e) {
      $transaction->rollBack();
      throw $e;
    }
    unset($transaction);
  }

}
