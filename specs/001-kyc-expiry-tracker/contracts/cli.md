# CLI Contract: `kyc-tracker`

Run as `python -m kyc_tracker <command> [options]`.

## Global options (all commands)
| Option | Default | Description |
|--------|---------|-------------|
| `--reference-date YYYY-MM-DD` | today | Reference date for classification |
| `--data PATH` | `data/customers.json` | Customer/document file |
| `--state PATH` | `data/state.json` | Last-status file |
| `--audit PATH` | `data/audit.jsonl` | Audit log file |

## `list [--status {expired,expiring-soon,valid}]`
Prints a table, one row per document: customer, document id, type, masked number, expiry date, status. With `--status`, only matching rows; if none, prints `No documents match.` Exit 0.

## `summary`
Prints one line per status with its count, then `Total`. Counts always sum to total. Exit 0.

## `audit`
Read-only. Prints the audit log entries in order (masked numbers only); `No audit entries.` if empty. Exit 0.

## Errors
Invalid date or data file problem: message on stderr, exit code 2, no state/audit changes. Unknown command or option: argparse usage error, exit code 2.

## Guarantees
- Full document numbers never appear in stdout, stderr, state or audit.
- Same data, state and reference date give identical output.
