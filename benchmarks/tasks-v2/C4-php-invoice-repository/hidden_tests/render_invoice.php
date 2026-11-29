<?php
// Renders invoice.php for one id in a separate process (invoice.php calls exit).
// Usage: php render_invoice.php <id>
$app = dirname(__DIR__, 2);
$db = $app . '/data/maintenance.db';
if (!file_exists($db)) {
    $pdo = new PDO('sqlite:' . $db);
    $pdo->exec(file_get_contents($app . '/schema.sql'));
    $pdo = null;
}
$_GET['id'] = $argv[1];
chdir($app);
include $app . '/invoice.php';
