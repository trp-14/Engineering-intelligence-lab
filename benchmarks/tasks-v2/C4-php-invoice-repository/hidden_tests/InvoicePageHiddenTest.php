<?php
use PHPUnit\Framework\TestCase;

/**
 * Hidden acceptance tests for C4: invoice.php refactored onto a repository with prepared
 * statements. Valid work orders must render byte-for-byte the same HTML as before.
 */
class InvoicePageHiddenTest extends TestCase
{
    private static function render(string $id): string
    {
        $cmd = escapeshellarg(PHP_BINARY) . ' ' . escapeshellarg(__DIR__ . '/render_invoice.php') . ' ' . escapeshellarg($id) . ' 2>&1';
        return (string) shell_exec($cmd);
    }

    private static function normalize(string $html): string
    {
        return str_replace("\r\n", "\n", $html);
    }

    public function golden(): array
    {
        return array(array('1041'), array('1042'), array('1043'));
    }

    /** @dataProvider golden */
    public function test_valid_work_order_renders_identical_html(string $id)
    {
        $expected = self::normalize(file_get_contents(__DIR__ . "/golden/invoice-$id.html"));
        $this->assertSame($expected, self::normalize(self::render($id)));
    }

    public function injection(): array
    {
        return array(
            array('1041 OR 1=1'),
            array('0 UNION SELECT 1,2,3,4,5,6,7'),
            array('abc'),
            array("1041'"),
            array('9999'),
        );
    }

    /** @dataProvider injection */
    public function test_invalid_or_malicious_id_shows_not_found(string $id)
    {
        $this->assertSame('Work order not found', trim(self::render($id)));
    }

    public function test_sql_moved_into_repository_with_prepared_statements()
    {
        $app = dirname(__DIR__, 2);
        $page = file_get_contents($app . '/invoice.php');
        $this->assertDoesNotMatchRegularExpression('/\bSELECT\b/i', $page, 'invoice.php must not contain SQL any more');
        $repo = $app . '/includes/work_order_repository.php';
        $this->assertFileExists($repo);
        $code = file_get_contents($repo);
        $this->assertMatchesRegularExpression('/->prepare\s*\(/', $code);
        $this->assertDoesNotMatchRegularExpression('/(SELECT|WHERE)[^;]*["\']\s*\.\s*\$/i', $code, 'no SQL built by string concatenation');
    }
}
