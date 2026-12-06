<?php

declare(strict_types=1);

/**
 * Standalone adapter contract test using fake Drupal interfaces and DB.
 * This deliberately does NOT claim real Drupal database integration coverage.
 */
namespace Drupal\Component\Datetime {
  interface TimeInterface {
    public function getCurrentTime();
  }
}
namespace Drupal\Core\Session {
  interface AccountInterface {
    public function id();
    public function isAnonymous();
    public function hasPermission($permission);
  }
}
namespace Drupal\Core\Entity {
  interface EntityTypeManagerInterface {
    public function getStorage($type);
  }
}
namespace Symfony\Component\HttpKernel\Exception {
  class AccessDeniedHttpException extends \RuntimeException {}
  class NotFoundHttpException extends \RuntimeException {}
}
namespace Drupal\Core\Database {
  class Connection {
    public array $rows = ['evolve_aqua_batch' => [], 'evolve_aqua_event' => []];
    public bool $failEvent = FALSE;
    public bool $conflict = FALSE;

    public function select($table, $alias) { return new Query($this, $table, 'select'); }
    public function insert($table) { return new Query($this, $table, 'insert'); }
    public function update($table) { return new Query($this, $table, 'update'); }
    public function startTransaction() {
      return new Transaction($this, $this->rows);
    }
  }

  final class Transaction {
    public function __construct(private Connection $db, private array $snapshot) {}
    public function rollBack(): void { $this->db->rows = $this->snapshot; }
  }

  final class Result implements \IteratorAggregate {
    public function __construct(private array $rows) {}
    public function fetchAssoc() { return $this->rows[0] ?? FALSE; }
    public function getIterator(): \Traversable {
      return new \ArrayIterator(array_map(fn($row) => (object) $row, $this->rows));
    }
  }

  final class Query {
    private array $values = [];
    private array $conditions = [];
    private ?string $sort = NULL;
    private string $direction = 'ASC';
    private int $limit = 1000000;

    public function __construct(private Connection $db, private string $table, private string $op) {}
    public function fields($fields) {
      if (is_array($fields)) $this->values = $fields;
      return $this;
    }
    public function condition($key, $value, $op = '=') {
      $this->conditions[] = [$key, $value, $op];
      return $this;
    }
    public function orderBy($field, $direction = 'ASC') {
      $this->sort = $field;
      $this->direction = $direction;
      return $this;
    }
    public function range($offset, $limit) {
      if ($offset !== 0) throw new \LogicException('Unexpected offset');
      $this->limit = $limit;
      return $this;
    }
    private function matches(array $row): bool {
      foreach ($this->conditions as [$key, $value, $op]) {
        $ok = match ($op) {
          '=' => $row[$key] == $value,
          '<' => $row[$key] < $value,
          '>' => $row[$key] > $value,
          default => throw new \LogicException('Unsupported predicate'),
        };
        if (!$ok) return FALSE;
      }
      return TRUE;
    }
    public function execute() {
      $rows = &$this->db->rows[$this->table];
      if ($this->op === 'select') {
        $result = array_values(array_filter($rows, fn($row) => $this->matches($row)));
        if ($this->sort !== NULL) {
          usort($result, fn($a, $b) => ($a[$this->sort] <=> $b[$this->sort]) * ($this->direction === 'DESC' ? -1 : 1));
        }
        return new Result(array_slice($result, 0, $this->limit));
      }
      if ($this->op === 'insert') {
        if ($this->table === 'evolve_aqua_event' && $this->db->failEvent) {
          throw new \RuntimeException('Event write failed');
        }
        foreach ($rows as $row) {
          if ($this->table === 'evolve_aqua_batch' && $row['animal_id'] === $this->values['animal_id']) {
            throw new \RuntimeException('Duplicate animal asset');
          }
          if ($this->table === 'evolve_aqua_event' && $row['batch_id'] === $this->values['batch_id'] && $row['revision'] === $this->values['revision']) {
            throw new \RuntimeException('Duplicate revision');
          }
        }
        $id = count($rows) + 1;
        $rows[$id] = ['id' => $id] + $this->values;
        return (string) $id;
      }
      if ($this->db->conflict) return 0;
      $count = 0;
      foreach ($rows as &$row) {
        if ($this->matches($row)) {
          $row = array_replace($row, $this->values);
          $count++;
        }
      }
      return $count;
    }
  }
}
namespace {
  use Drupal\Component\Datetime\TimeInterface;
  use Drupal\Core\Database\Connection;
  use Drupal\Core\Entity\EntityTypeManagerInterface;
  use Drupal\Core\Session\AccountInterface;
  use Drupal\evolve_aquaculture\BatchRepository;
  use Symfony\Component\HttpKernel\Exception\AccessDeniedHttpException;

  require __DIR__ . '/../modules/evolve_aquaculture/src/Ledger.php';
  require __DIR__ . '/../modules/evolve_aquaculture/src/BatchRepository.php';

  final class Clock implements TimeInterface {
    public function getCurrentTime() { return 100; }
  }
  final class Account implements AccountInterface {
    public array $permissions = ['view evolve aquaculture', 'record evolve aquaculture', 'administer evolve aquaculture'];
    public int $uid = 42;
    public function id() { return $this->uid; }
    public function isAnonymous() { return $this->uid === 0; }
    public function hasPermission($permission) { return in_array($permission, $this->permissions, TRUE); }
  }
  final class Asset {
    public bool $read = TRUE;
    public bool $write = TRUE;
    public string $status = 'active';
    public function __construct(private string $type) {}
    public function bundle() { return $this->type; }
    public function get($name) { return (object) ['value' => $this->status]; }
    public function access($action, $account) { return $action === 'update' ? $this->write : $this->read; }
  }
  final class Assets implements EntityTypeManagerInterface {
    public array $assets;
    public function __construct() { $this->assets = [1 => new Asset('water'), 2 => new Asset('animal'), 3 => new Asset('animal')]; }
    public function getStorage($type) { return $this; }
    public function load($id) { return $this->assets[$id] ?? NULL; }
  }

  function assertSame(mixed $expected, mixed $actual): void {
    if ($expected !== $actual) {
      throw new \RuntimeException('Expected ' . var_export($expected, TRUE) . ', got ' . var_export($actual, TRUE));
    }
  }
  function rejected(callable $fn, string $class): void {
    try {
      $fn();
    }
    catch (\Throwable $e) {
      if ($e instanceof $class) return;
      throw $e;
    }
    throw new \RuntimeException('Expected rejection: ' . $class);
  }

  function setup(): array {
    $db = new Connection();
    $assets = new Assets();
    $account = new Account();
    return [$db, $assets, $account, new BatchRepository($db, $assets, $account, new Clock())];
  }

  $input = [
    'name' => 'Batch A', 'species' => 'Catfish', 'pond_id' => 1, 'animal_id' => 2,
    'count' => '100', 'biomass_kg' => '10.000', 'reference' => 'STOCK-1',
    'do_min' => '4.00', 'ph_min' => '6.50', 'ph_max' => '8.50', 'tan_max' => '1.000',
    'temp_min' => '24.00', 'temp_max' => '32.00',
  ];
  $feed = ['weight_kg' => '1.250', 'amount_ngn' => '150.25', 'reference' => 'FEED-1'];

  $tests = [];
  $tests['creation and event actor'] = function () use ($input) {
    [$db, $assets, $account, $repo] = setup();
    $id = $repo->create($input);
    assertSame(1, $id);
    assertSame(100, $repo->get($id)['live_count']);
    assertSame(42, $repo->events($id)[0]['actor_uid']);
    assertSame('stock', $repo->events($id)[0]['action']);
    assertSame(1, count($repo->list()['rows']));
  };
  $tests['native asset and module access'] = function () use ($input, $feed) {
    [$db, $assets, $account, $repo] = setup();
    rejected(fn() => $repo->create(array_replace($input, ['pond_id' => 2])), AccessDeniedHttpException::class);
    $assets->assets[1]->status = 'archived';
    rejected(fn() => $repo->create($input), DomainException::class);
    $assets->assets[1]->status = 'active';
    $id = $repo->create($input);
    $assets->assets[2]->read = FALSE;
    rejected(fn() => $repo->get($id), AccessDeniedHttpException::class);
    assertSame([], $repo->list()['rows']);
    $assets->assets[2]->read = TRUE;
    $assets->assets[2]->write = FALSE;
    assertSame(FALSE, $repo->canRecord($repo->get($id)));
    rejected(fn() => $repo->record($id, 0, 'feed', $feed), AccessDeniedHttpException::class);
    $account->uid = 0;
    rejected(fn() => $repo->list(), AccessDeniedHttpException::class);
  };
  $tests['duplicate asset rejected'] = function () use ($input) {
    [$db, $assets, $account, $repo] = setup();
    $repo->create($input);
    rejected(fn() => $repo->create($input), RuntimeException::class);
    assertSame(1, count($db->rows['evolve_aqua_batch']));
    assertSame(1, count($db->rows['evolve_aqua_event']));
  };
  $tests['record, stale revision and immutable audit'] = function () use ($input, $feed) {
    [$db, $assets, $account, $repo] = setup();
    $id = $repo->create($input);
    $repo->record($id, 0, 'feed', $feed);
    assertSame(1250, $repo->get($id)['feed_g']);
    assertSame(15025, $repo->get($id)['feed_cost_kobo']);
    assertSame(1, $repo->get($id)['revision']);
    rejected(fn() => $repo->record($id, 0, 'feed', $feed), DomainException::class);
    assertSame(2, count($repo->events($id)));
    assertSame(1, $repo->events($id)[0]['revision']);
  };
  $tests['simulated compare and swap conflict'] = function () use ($input, $feed) {
    [$db, $assets, $account, $repo] = setup();
    $id = $repo->create($input);
    $before = $db->rows;
    $db->conflict = TRUE;
    rejected(fn() => $repo->record($id, 0, 'feed', $feed), DomainException::class);
    assertSame($before, $db->rows);
  };
  $tests['failed event rolls back summary and stocking'] = function () use ($input, $feed) {
    [$db, $assets, $account, $repo] = setup();
    $db->failEvent = TRUE;
    rejected(fn() => $repo->create($input), RuntimeException::class);
    assertSame([], $db->rows['evolve_aqua_batch']);
    $db->failEvent = FALSE;
    $id = $repo->create($input);
    $before = $db->rows;
    $db->failEvent = TRUE;
    rejected(fn() => $repo->record($id, 0, 'feed', $feed), RuntimeException::class);
    assertSame($before, $db->rows);
  };

  foreach ($tests as $name => $run) {
    $run();
    echo "PASS $name\n";
  }
  echo count($tests) . " aquaculture simulated repository tests passed.\n";
}
