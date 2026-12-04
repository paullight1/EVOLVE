<?php
/**
 * Native PHP/MariaDB integration fixture. Never point this at a customer DB.
 * Tests the extension's actual SQL with minimal pinned QloApps-shaped tables.
 */
if (PHP_SAPI !== 'cli') exit(1);
define('_PS_VERSION_', '1.8.0');
define('_DB_PREFIX_', 'fixture_');
class HotelBookingDetail {
    const STATUS_ASSIGNED = 1;
    const STATUS_CHECKED_IN = 2;
    const STATUS_CHECKED_OUT = 3;
    const STATUS_CANCELLED = 5;
}
class HotelRoomInformation { const STATUS_ACTIVE = 1; }
class OrderReturn {
    public static function getRefundedBookingIdsSubquery() {
        return 'SELECT booking_id FROM fixture_refunded';
    }
}
require __DIR__.'/../core/modules/evolveoperations/classes/EvolveHotelOperationsStore.php';

function same($expected, $actual, $label) {
    if ($expected !== $actual) {
        throw new RuntimeException($label.' expected '.var_export($expected, true).' got '.var_export($actual, true));
    }
}
function reject(callable $callback, $type, $label) {
    try { $callback(); } catch (Throwable $e) {
        if ($e instanceof $type) return;
        throw $e;
    }
    throw new RuntimeException('Expected rejection: '.$label);
}
class FixtureDb {
    public $pdo;
    private $affected = 0;
    public function __construct(PDO $pdo) { $this->pdo = $pdo; }
    public function executeS($sql, $array = true, $cache = true) {
        return $this->pdo->query($sql)->fetchAll(PDO::FETCH_ASSOC);
    }
    public function execute($sql, $cache = true) {
        $this->affected = $this->pdo->exec($sql);
        return $this->affected !== false;
    }
    public function Affected_Rows() { return $this->affected; }
}
$dsn = getenv('EVOLVE_HOTEL_TEST_DSN');
if (!$dsn || !str_contains($dsn, 'dbname=evolve_hotel_test;')) throw new RuntimeException('A dedicated test DB is required.');
$pdo = new PDO($dsn, getenv('EVOLVE_HOTEL_TEST_USER'), getenv('EVOLVE_HOTEL_TEST_PASSWORD'), array(PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION));
$db = new FixtureDb($pdo);
$pdo->exec("SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION'");
foreach (array('evolve_turnover_event','htl_booking_status_history','htl_booking_detail','htl_room_information','orders','refunded') as $table) {
    $pdo->exec('DROP TABLE IF EXISTS fixture_'.$table);
}
$pdo->exec('CREATE TABLE fixture_orders (id_order INT PRIMARY KEY, id_shop INT NOT NULL) ENGINE=InnoDB');
$pdo->exec('CREATE TABLE fixture_htl_room_information (id INT PRIMARY KEY, id_hotel INT NOT NULL, id_status INT NOT NULL) ENGINE=InnoDB');
$pdo->exec('CREATE TABLE fixture_htl_booking_detail (id INT PRIMARY KEY, id_order INT NOT NULL, id_hotel INT NOT NULL, id_room INT NOT NULL,
    id_status INT NOT NULL, room_num VARCHAR(64), room_type_name VARCHAR(64), date_from DATETIME, date_to DATETIME) ENGINE=InnoDB');
$pdo->exec('CREATE TABLE fixture_htl_booking_status_history (id_booking_status_history INT PRIMARY KEY, id_htl_booking INT NOT NULL,
    id_status_to INT NOT NULL, date_add DATETIME NOT NULL) ENGINE=InnoDB');
$pdo->exec('CREATE TABLE fixture_refunded (booking_id INT PRIMARY KEY) ENGINE=InnoDB');
$db->execute(EvolveHotelOperationsStore::schemaSql());
$db->execute(EvolveHotelOperationsStore::schemaSql()); // idempotent schema setup
$pdo->exec('INSERT INTO fixture_orders VALUES (1,1),(2,2)');
$pdo->exec('INSERT INTO fixture_htl_room_information VALUES (1,10,1),(2,10,1),(3,10,1),(4,20,1),(5,10,2),(6,10,1),(7,10,1),(8,10,1)');
$booking = $pdo->prepare('INSERT INTO fixture_htl_booking_detail VALUES (?,?,?,?,?,?,?,?,?)');
function stay($id, $order, $hotel, $room, $status, $start='2026-01-02 12:00:00', $end='2026-01-04 12:00:00') {
    global $booking;
    $booking->execute(array($id,$order,$hotel,$room,$status,'Room '.$room,'Standard',$start,$end));
}
stay(1,1,10,1,1); // arrival
stay(2,1,10,2,2); // due departure
stay(3,1,10,3,3); // turnover
stay(4,1,20,4,3); // another hotel
stay(5,2,10,7,3); // another shop
stay(6,1,10,5,3); // inactive
stay(7,1,10,6,1); // refunded
stay(8,1,10,8,5); // cancelled
$pdo->exec('INSERT INTO fixture_refunded VALUES (7)');
$history = $pdo->prepare('INSERT INTO fixture_htl_booking_status_history VALUES (?,?,?,?)');
function history($id,$booking,$status) {
    global $history;
    $history->execute(array($id,$booking,$status,'2026-01-03 09:00:00'));
}
history(10,3,3); history(11,4,3); history(12,5,3); history(13,6,3);
$store = new EvolveHotelOperationsStore($db, array(10), array(1));
$day='2026-01-04';
same(array(1), array_map('intval',array_column($store->arrivals(10,$day)['rows'],'booking_id')), 'arrival overlap excludes refunded/cancelled');
same(array(2), array_map('intval',array_column($store->departures(10,$day)['rows'],'booking_id')), 'due departure');
$turns = $store->turnovers(10,$day)['rows'];
same(array(10,13), array_map('intval',array_column($turns,'history_id')), 'only scoped checkout events');
same(0, (int)$turns[1]['actionable'], 'inactive blocked');
same(false,$store->advance(10,10,1,9),'cannot skip cleaning start');
same(false,$store->advance(10,12,0,9),'other shop');
same(false,$store->advance(10,13,0,9),'inactive room');
reject(fn()=>$store->advance(20,11,0,9),DomainException::class,'other hotel');
reject(fn()=>$store->arrivals(20,$day),DomainException::class,'other hotel read');
reject(fn()=>(new EvolveHotelOperationsStore($db,array(10),array()))->departures(10,$day),DomainException::class,'no shops');
reject(fn()=>EvolveHotelOperationsStore::day('2026-02-30'),InvalidArgumentException::class,'impossible date');
reject(fn()=>EvolveHotelOperationsStore::day('2026-01-04" OR 1=1'),InvalidArgumentException::class,'invalid date');
reject(fn()=>$store->advance(10,10,3,9),InvalidArgumentException::class,'invalid next stage');
same(true,$store->advance(10,10,0,9),'start cleaning');
same(false,$store->advance(10,10,0,9),'stale replay');
same(true,$store->advance(10,10,1,10),'mark cleaned');
same(true,$store->advance(10,10,2,11),'inspect');
$events=$pdo->query('SELECT stage,id_employee FROM fixture_evolve_turnover_event ORDER BY stage')->fetchAll(PDO::FETCH_NUM);
same(array(array(1,9),array(2,10),array(3,11)),array_map(fn($r)=>array_map('intval',$r),$events),'append-only audit');
same(3,(int)$pdo->query('SELECT id_status FROM fixture_htl_booking_detail WHERE id=3')->fetchColumn(),'native status unchanged');
// New checkout for same booking after a reversal is independent.
$pdo->exec('UPDATE fixture_htl_booking_detail SET id_status=2 WHERE id=3'); history(20,3,2);
same(false,$store->advance(10,10,2,12),'reverted event cannot advance');
$pdo->exec('UPDATE fixture_htl_booking_detail SET id_status=3 WHERE id=3'); history(21,3,3);
same(true,$store->advance(10,21,0,12),'new checkout starts independently');
stay(9,1,10,3,2); history(22,9,2);
same(false,$store->advance(10,21,1,12),'occupied room blocked');
$pdo->exec('UPDATE fixture_htl_booking_detail SET id_status=3 WHERE id=9'); history(23,9,3);
same(false,$store->advance(10,21,1,12),'superseded checkout blocked');
same(true,$store->advance(10,23,0,13),'latest checkout actionable');
// The UNIQUE constraint is the final guard even with a race/retry.
reject(fn()=>$pdo->exec('INSERT INTO fixture_evolve_turnover_event (id_history,stage,id_employee,recorded_at) VALUES (23,1,99,NOW())'),PDOException::class,'duplicate stage DB constraint');
for($i=100;$i<302;$i++) stay($i,1,10,1,1);
$list=$store->arrivals(10,$day);
same(200,count($list['rows']),'bound');
same(true,$list['partial'],'truncated list explicit');
echo "PASS: scoped reception queries, refund exclusion, native checkout events, ordered housekeeping, audit, stale/duplicate rejection, reversal, occupancy, supersession, validation, and limits.\n";
