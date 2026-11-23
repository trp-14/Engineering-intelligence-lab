<?php
// Legacy DB helper: one global connection.
require_once dirname(__DIR__) . '/config.php';

function db()
{
    global $CONFIG;
    static $pdo = null;
    if ($pdo === null) {
        $pdo = new PDO('sqlite:' . $CONFIG['db_path']);
        $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        $pdo->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
    }
    return $pdo;
}

function db_query($sql)
{
    return db()->query($sql)->fetchAll();
}
