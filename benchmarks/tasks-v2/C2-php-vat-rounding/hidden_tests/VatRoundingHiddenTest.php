<?php
use PHPUnit\Framework\TestCase;

/** Hidden acceptance tests for C2: VAT must be charged on the rounded net amount (billing rule 4). */
class VatRoundingHiddenTest extends TestCase
{
    private static function labour($qty, $price) { return array('type' => 'labour', 'qty' => (string) $qty, 'unit_price' => (string) $price); }
    private static function part($qty, $price)   { return array('type' => 'part',   'qty' => (string) $qty, 'unit_price' => (string) $price); }

    public function test_ticket_wo_2051()
    {
        $inv = calculate_invoice(array(self::labour('3.25', '158.85'), self::part(1, '12.50')), 'contract', false);
        $this->assertEqualsWithDelta(477.14, $inv['net'], 0.001);
        $this->assertEqualsWithDelta(52.49, $inv['tax'], 0.001);
        $this->assertEqualsWithDelta(529.63, $inv['total'], 0.001);
    }

    public function test_invoice_that_was_one_cent_too_high_is_not_rounded_up()
    {
        // 1.5 h at 189.95 for a contract customer + part 48.25: net 304.68, VAT 33.51, total 338.19
        $inv = calculate_invoice(array(self::labour('1.5', '189.95'), self::part(1, '48.25')), 'contract', false);
        $this->assertEqualsWithDelta(33.51, $inv['tax'], 0.001);
        $this->assertEqualsWithDelta(338.19, $inv['total'], 0.001);
    }

    public function test_vat_is_charged_on_rounded_net()
    {
        foreach (array(array('1.25', '175.25', '48.25'), array('3.25', '158.85', '35.50')) as $c) {
            $inv = calculate_invoice(array(self::labour($c[0], $c[1]), self::part(1, $c[2])), 'contract', false);
            $this->assertEqualsWithDelta(round($inv['net'] * 0.11, 2), $inv['tax'], 0.001, json_encode($c));
            $this->assertEqualsWithDelta($inv['net'] + $inv['tax'], $inv['total'], 0.001, json_encode($c));
        }
    }

    public function test_exact_amounts_are_not_rounded_up()
    {
        $inv = calculate_invoice(array(self::labour(2, '150.00'), self::part(4, '35.50')), 'standard', false);
        $this->assertEqualsWithDelta(48.62, $inv['tax'], 0.001);
        $this->assertEqualsWithDelta(490.62, $inv['total'], 0.001);
        $inv = calculate_invoice(array(self::labour('0.1', '1.00')), 'standard', false);
        $this->assertEqualsWithDelta(0.01, $inv['tax'], 0.001);   // 0.011 -> 0.01, not 0.02
        $this->assertEqualsWithDelta(0.11, $inv['total'], 0.001);
    }

    public function test_return_shape_is_unchanged()
    {
        $inv = calculate_invoice(array(self::labour(1, '10')), 'contract');
        $this->assertSame(array('labour', 'parts', 'net', 'tax', 'total'), array_keys($inv));
    }
}
