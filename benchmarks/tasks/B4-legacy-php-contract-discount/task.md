Bug report from Finance (ticket FIN-217)

Invoices for customers on a maintenance contract are wrong when the work order includes spare parts.

Example: work order WO-1042 (contract customer "Penang Wafer Fab", not a rush job) has 3 hours of labour at 150.00 and 2 coolant filters at 80.00. The invoice shows a total of MYR 609.39, but Finance calculates MYR 627.15. According to the contract terms, contract customers get a 10% discount on labour only.

Please fix this in the legacy maintenance app in `legacy-lab/php-maintenance`. All other billing behaviour must stay exactly as it is today. Add a test that covers this case.
