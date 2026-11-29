<?php
use PHPUnit\Framework\TestCase;

/** Hidden tests for S2: the app must open its local SQLite database again. */
class DbConnectionHiddenTest extends TestCase
{
    public function test_config_points_to_the_data_folder()
    {
        require dirname(__DIR__, 2) . '/config.php';
        $this->assertSame('maintenance.db', basename($CONFIG['db_path']));
        $this->assertSame('data', basename(dirname($CONFIG['db_path'])));
    }

    public function test_database_opens_and_has_the_schema()
    {
        require dirname(__DIR__, 2) . '/config.php';
        $path = $CONFIG['db_path'];
        if (!file_exists($path) && is_dir(dirname($path))) {
            $pdo = new PDO('sqlite:' . $path);
            $pdo->exec(file_get_contents(dirname(__DIR__, 2) . '/schema.sql'));
        }
        $pdo = new PDO('sqlite:' . $path);
        $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        $this->assertGreaterThan(0, (int) $pdo->query('SELECT COUNT(*) FROM work_orders')->fetchColumn());
    }
}
