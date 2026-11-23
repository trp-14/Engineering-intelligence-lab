<?php
// Invoice page. Typical legacy page: SQL, business logic and HTML in one file.
// Known issues (see legacy-lab/README.md): SQL built from $_GET, no output escaping.
require_once __DIR__ . '/includes/db.php';
require_once __DIR__ . '/includes/billing.php';

$id = $_GET['id'];
$wo = db_query("SELECT w.*, c.name AS customer_name, c.customer_type FROM work_orders w JOIN customers c ON c.id = w.customer_id WHERE w.id = " . $id);
if (count($wo) == 0) {
    echo "Work order not found";
    exit;
}
$wo = $wo[0];
$items = db_query("SELECT * FROM work_order_items WHERE work_order_id = " . $id);
$inv = calculate_invoice($items, $wo['customer_type'], $wo['is_rush'] == 1);
?>
<html>
<head><title>Invoice <?php echo $wo['code']; ?></title></head>
<body>
<h1>Invoice <?php echo $wo['code']; ?></h1>
<p>Customer: <?php echo $wo['customer_name']; ?> (<?php echo $wo['customer_type']; ?>)</p>
<table border="1">
  <tr><th>Item</th><th>Type</th><th>Qty</th><th>Unit price</th><th>Line</th></tr>
  <?php foreach ($items as $it) { ?>
  <tr>
    <td><?php echo $it['description']; ?></td>
    <td><?php echo $it['type']; ?></td>
    <td><?php echo $it['qty']; ?></td>
    <td><?php echo format_money($it['unit_price']); ?></td>
    <td><?php echo format_money(wo_line_total($it)); ?></td>
  </tr>
  <?php } ?>
</table>
<p>Labour: <?php echo format_money($inv['labour']); ?></p>
<p>Parts: <?php echo format_money($inv['parts']); ?></p>
<p>Net: <?php echo format_money($inv['net']); ?></p>
<p>VAT: <?php echo format_money($inv['tax']); ?></p>
<p><b>Total: <?php echo format_money($inv['total']); ?></b></p>
</body>
</html>
