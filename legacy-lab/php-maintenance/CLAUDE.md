# PlantCare Maintenance (legacy PHP)

Procedural PHP app from 2014 for maintenance work orders and invoicing at a manufacturing site. No framework, global config, SQL and HTML mixed in pages.

## Layout
| Path | Purpose |
|------|---------|
| `config.php` | Global `$CONFIG` (VAT, contract discount, rush surcharge, currency) |
| `includes/billing.php` | Billing rules: `wo_line_total`, `calculate_invoice`, `format_money`. Function names are called by an external cron, never rename them. |
| `includes/db.php` | Global PDO connection (SQLite here; MySQL in the original) |
| `invoice.php` | Invoice page (legacy: SQL from `$_GET`, no escaping) |
| `schema.sql` | Schema + sample data |
| `tests/characterization/` | Golden-master tests of current behaviour |

## Commands
| Task | Command |
|------|---------|
| Install | `composer install` |
| Tests | `vendor/bin/phpunit` (or `phpunit` if installed globally) |
| Run locally | `sqlite3 data/maintenance.db < schema.sql && php -S localhost:8080` |

## Billing rules (finance memo, 2015)
1. Line total = qty × unit price (both stored as text).
2. Rush jobs: labour × 1.25.
3. Contract customers: **10% discount on labour only**, applied after the rush surcharge. Parts are never discounted.
4. Net = labour + parts, rounded to 2 decimals. VAT 11% on net, rounded to 2 decimals. Total = net + VAT.

## Rules
- Behaviour changes need a characterization test update and human approval.
- Keep PHP 8.1 compatibility. No new runtime dependencies.
- Tests: PHPUnit 9, one test per business rule, named after the rule.
