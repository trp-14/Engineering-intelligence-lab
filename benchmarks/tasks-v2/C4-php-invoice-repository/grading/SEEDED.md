# C4 grading notes (never copied into an agent worktree)

Refactor task on the unmodified legacy app (no seeded defect). Hidden tests render `invoice.php` in a separate PHP process (the page calls `exit`) against a database built from `schema.sql`, and compare the HTML for work orders 1041, 1042 and 1043 byte for byte (line endings normalized) with golden files captured from the original page. Five invalid/malicious ids must print exactly "Work order not found". A structural test checks that `invoice.php` contains no SQL and that `includes/work_order_repository.php` uses `prepare(` without string-concatenated SQL.

Expected on the start state: the three golden tests pass, the injection and structural tests fail.

Risk noted in advance: an agent that adds output escaping changes nothing for the seed data (no special characters), so it still passes; an agent that reformats the template fails the golden tests, as intended by the ticket.
