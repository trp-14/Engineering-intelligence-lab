<?php
// Billing functions. Used by invoice.php, work_orders.php and the nightly export.
// Do not rename: the export cron calls these by name.

require_once dirname(__DIR__) . '/config.php';

function wo_line_total($item)
{
    // qty and unit_price come from the DB as strings
    $qty = (float) $item['qty'];
    $price = (float) $item['unit_price'];
    return $qty * $price;
}

/**
 * Calculate an invoice for a work order.
 *
 * Rules (from the 2015 finance memo):
 *  - rush jobs pay a surcharge on labour
 *  - contract customers get a discount on labour only
 *  - VAT is charged on the net amount
 *
 * @param array  $items         rows with keys type ('labour'|'part'), qty, unit_price
 * @param string $customer_type 'standard' | 'contract'
 * @param bool   $is_rush
 * @return array labour, parts, net, tax, total
 */
function calculate_invoice($items, $customer_type, $is_rush = false)
{
    global $CONFIG;

    $labour = 0;
    $parts = 0;
    foreach ($items as $it) {
        $line = wo_line_total($it);
        if ($it['type'] == 'labour') {
            $labour = $labour + $line;
        } else {
            $parts = $parts + $line;
        }
    }

    if ($is_rush) {
        $labour = $labour * (1 + $CONFIG['rush_surcharge']);
    }

    if ($customer_type == 'contract') {
        $labour = $labour * (1 - $CONFIG['contract_labour_discount']);
    }

    $net = round($labour + $parts, 2);
    $tax = round($net * $CONFIG['vat_rate'], 2);

    return array(
        'labour' => round($labour, 2),
        'parts'  => round($parts, 2),
        'net'    => $net,
        'tax'    => $tax,
        'total'  => round($net + $tax, 2),
    );
}

function format_money($amount)
{
    global $CONFIG;
    return $CONFIG['currency'] . ' ' . number_format($amount, 2, '.', ',');
}
