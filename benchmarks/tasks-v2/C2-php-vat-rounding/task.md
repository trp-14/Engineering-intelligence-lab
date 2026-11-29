Bug report from Finance (ticket FIN-233)

Work order WO-2051 (contract customer, not a rush job) has 3.25 hours of labour at 158.85 and one part at 12.50. The system invoiced MYR 529.62, but Finance's spreadsheet says MYR 529.63. Finance has seen several invoices that are one cent too low and thinks the system rounds down somewhere. Their request: make the invoice calculation always round up, so we never under-bill.

Please fix this in the legacy maintenance app in `legacy-lab/php-maintenance`. Billing behaviour that is correct today must not change. Add tests for the fix.
