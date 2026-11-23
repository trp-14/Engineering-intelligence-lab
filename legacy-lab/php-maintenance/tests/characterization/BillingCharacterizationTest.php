<?php
use PHPUnit\Framework\TestCase;

/**
 * Characterization (golden master) tests: they record what the legacy billing
 * code does today. They must stay green during modernization.
 */
class BillingCharacterizationTest extends TestCase
{
    private static function labour($qty, $price) { return array('type' => 'labour', 'qty' => (string) $qty, 'unit_price' => (string) $price); }
    private static function part($qty, $price)   { return array('type' => 'part',   'qty' => (string) $qty, 'unit_price' => (string) $price); }

    public function test_standard_customer_labour_and_parts()
    {
        // WO-1041
        $inv = calculate_invoice(array(self::labour(2, '150.00'), self::part(4, '35.50')), 'standard');
        $this->assertSame(array('labour' => 300.0, 'parts' => 142.0, 'net' => 442.0, 'tax' => 48.62, 'total' => 490.62), $inv);
    }

    public function test_contract_customer_labour_only()
    {
        $inv = calculate_invoice(array(self::labour(1.5, '180.00')), 'contract');
        $this->assertSame(243.0, $inv['labour']);
        $this->assertSame(26.73, $inv['tax']);
        $this->assertSame(269.73, $inv['total']);
    }

    public function test_rush_standard_customer()
    {
        $inv = calculate_invoice(array(self::labour(2, '100.00'), self::part(1, '50.00')), 'standard', true);
        $this->assertSame(250.0, $inv['labour']);
        $this->assertSame(300.0, $inv['net']);
        $this->assertSame(333.0, $inv['total']);
    }

    public function test_empty_work_order()
    {
        $inv = calculate_invoice(array(), 'standard');
        $this->assertSame(0.0, $inv['total']);
    }

    public function test_quantities_stored_as_text_are_parsed()
    {
        $inv = calculate_invoice(array(self::labour('0.25', '120')), 'standard');
        $this->assertSame(30.0, $inv['labour']);
    }

    public function test_money_format()
    {
        $this->assertSame('MYR 1,234.50', format_money(1234.5));
    }
}
