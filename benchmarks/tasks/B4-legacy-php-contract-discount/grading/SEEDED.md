# B4 seeded defect (never copied into an agent worktree)

`includes/billing.php::calculate_invoice` applies the contract discount to the **net amount (labour + parts)** instead of labour only. The `labour` field returned is still correct, so the bug only shows in `net`, `tax` and `total`, and only for contract customers with parts.

The visible characterization tests do not cover contract + parts, so the existing suite passes on the start state (as in a real legacy codebase).

Hidden tests check: WO-1042 from the ticket, contract + rush + parts, contract parts-only, standard customer with parts unchanged, and a rounding case.
