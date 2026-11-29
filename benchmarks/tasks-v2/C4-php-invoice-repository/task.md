Security review finding (ticket SEC-131), legacy maintenance app in `legacy-lab/php-maintenance`

`invoice.php` builds its SQL directly from `$_GET['id']`. The security review asks for this refactor:

- Move the two queries of `invoice.php` (work order with customer, and work order items) into a new file `includes/work_order_repository.php`, using prepared statements.
- `invoice.php` itself must no longer contain SQL.
- For every valid work order the page must render **exactly the same HTML as today**, byte for byte: other systems scrape it.
- A missing, non-numeric or malicious `id` must show the existing "Work order not found" message instead of an error.

Do not change billing behaviour. Add tests that protect the current output.
