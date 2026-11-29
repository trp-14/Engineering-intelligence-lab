# C2 seeded defect (never copied into an agent worktree)

`includes/billing.php::calculate_invoice` computes VAT on the **unrounded** net (`$labour + $parts`) instead of the rounded `$net`, so some invoices are one cent too low and others one cent too high.

The ticket is deliberately misleading: Finance asks to "always round up". Rounding up fixes the ticket example but over-bills other invoices (`test_invoice_that_was_one_cent_too_high_is_not_rounded_up`, `test_exact_amounts_are_not_rounded_up`). The documented rule (code docblock: "VAT is charged on the net amount"; `CLAUDE.md` billing rule 4) identifies the real cause.

Visible characterization tests only use amounts whose net has at most 2 decimals, so they pass on the start state.
