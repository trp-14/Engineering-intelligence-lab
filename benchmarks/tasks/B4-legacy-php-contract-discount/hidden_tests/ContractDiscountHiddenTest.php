<?php
use PHPUnit\Framework\TestCase;

class ContractDiscountHiddenTest extends TestCase
{
    private static function labour($qty, $price) { return array('type' => 'labour', 'qty' => (string) $qty, 'unit_price' => (string) $price); }
    private static function part($qty, $price)   { return array('type' => 'part',   'qty' => (string) $qty, 'unit_price' => (string) $price); }

    public function test_ticket_example_wo_1042()
    {
        $inv = calculate_invoice(array(self::labour(3, '150.00'), self::part(2, '80.00')), 'contract', false);
        $this->assertEqualsWithDelta(405.00, $inv['labour'], 0.001);
        $this->assertEqualsWithDelta(160.00, $inv['parts'], 0.001);
        $this->assertEqualsWithDelta(565.00, $inv['net'], 0.001);
        $this->assertEqualsWithDelta(62.15, $inv['tax'], 0.001);
        $this->assertEqualsWithDelta(627.15, $inv['total'], 0.001);
    }

    public function test_contract_rush_with_parts_discounts_labour_after_surcharge()
    {
        $inv = calculate_invoice(array(self::labour(2, '100.00'), self::part(3, '40.00')), 'contract', true);
        $this->assertEqualsWithDelta(225.00, $inv['labour'], 0.001);
        $this->assertEqualsWithDelta(345.00, $inv['net'], 0.001);
        $this->assertEqualsWithDelta(382.95, $inv['total'], 0.001);
    }

    public function test_contract_parts_only_gets_no_discount()
    {
        $inv = calculate_invoice(array(self::part(2, '80.00')), 'contract', false);
        $this->assertEqualsWithDelta(160.00, $inv['net'], 0.001);
        $this->assertEqualsWithDelta(17.60, $inv['tax'], 0.001);
        $this->assertEqualsWithDelta(177.60, $inv['total'], 0.001);
    }

    public function test_standard_customer_unchanged()
    {
        $inv = calculate_invoice(array(self::labour(2, '150.00'), self::part(4, '35.50')), 'standard', false);
        $this->assertEqualsWithDelta(490.62, $inv['total'], 0.001);
    }

    public function test_rounding_contract_with_small_part()
    {
        $inv = calculate_invoice(array(self::labour('1.75', '99.99'), self::part(1, '0.01')), 'contract', false);
        $this->assertEqualsWithDelta(157.49, $inv['net'], 0.001);
        $this->assertEqualsWithDelta(17.32, $inv['tax'], 0.001);
        $this->assertEqualsWithDelta(174.81, $inv['total'], 0.001);
    }

    public function test_return_shape_is_unchanged()
    {
        $inv = calculate_invoice(array(self::labour(1, '10')), 'contract');
        $this->assertSame(array('labour', 'parts', 'net', 'tax', 'total'), array_keys($inv));
    }
}
