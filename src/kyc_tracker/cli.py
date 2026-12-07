"""Command-line interface: ``python -m kyc_tracker list``.

This is the only place that reads today's date, and only when
``--reference-date`` is omitted; the date is then passed on explicitly.
"""

import argparse
import sys
from datetime import date

from .models import parse_iso_date
from .audit import read_entries
from .service import Row, evaluate, summarise
from .status import Status
from .store import DataError, load_customers

STATUS_CHOICES = {
    "expired": Status.EXPIRED,
    "expiring-soon": Status.EXPIRING_SOON,
    "valid": Status.VALID,
}

HEADERS = ("Customer", "Document", "Type", "Number", "Expiry", "Status")


def _common_options() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--reference-date", metavar="YYYY-MM-DD", default=None,
                        help="reference date for classification (default: today)")
    common.add_argument("--data", default="data/customers.json",
                        help="customer/document file")
    common.add_argument("--state", default="data/state.json",
                        help="last-evaluated status file")
    common.add_argument("--audit", default="data/audit.jsonl",
                        help="append-only audit log file")
    return common


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kyc-tracker",
                                     description="KYC Document Expiry Tracker")
    sub = parser.add_subparsers(dest="command", required=True)
    list_cmd = sub.add_parser("list", parents=[_common_options()],
                              help="list documents with status")
    list_cmd.add_argument("--status", choices=sorted(STATUS_CHOICES), default=None,
                          help="only show documents with this status")
    sub.add_parser("summary", parents=[_common_options()],
                   help="count documents per status")
    sub.add_parser("audit", parents=[_common_options()],
                   help="show the audit log (read-only)")
    return parser


def _format_table(rows: list[Row]) -> str:
    data = [
        (r.customer.name, r.document.document_id, r.document.type,
         r.document.number_masked, r.document.expiry_date.isoformat(), r.status.value)
        for r in rows
    ]
    widths = [max(len(HEADERS[i]), *(len(line[i]) for line in data)) if data else len(HEADERS[i])
              for i in range(len(HEADERS))]

    def fmt(cells):
        return "  ".join(c.ljust(w) for c, w in zip(cells, widths)).rstrip()

    return "\n".join([fmt(HEADERS), *(fmt(line) for line in data)])


def _format_audit(entry: dict) -> str:
    previous = entry["previous_status"] or "-"
    return (f"{entry['timestamp']}  {entry['document_id']}  {entry['number_masked']}  "
            f"{previous} -> {entry['new_status']}  ref {entry['reference_date']}  "
            f"{entry['reason']}")


def main(argv=None, *, today: date | None = None, clock=None) -> int:
    args = _build_parser().parse_args(argv)

    if args.command == "audit":
        entries = read_entries(args.audit)
        for entry in entries:
            print(_format_audit(entry))
        if not entries:
            print("No audit entries.")
        return 0

    if args.reference_date is None:
        reference_date = today if today is not None else date.today()
    else:
        try:
            reference_date = parse_iso_date(args.reference_date)
        except ValueError:
            print(f"Error: invalid reference date '{args.reference_date}' "
                  "(expected YYYY-MM-DD)", file=sys.stderr)
            return 2

    try:
        customers = load_customers(args.data)
    except DataError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    # Every document is evaluated first; the filter only narrows what is shown.
    extra = {"clock": clock} if clock is not None else {}
    try:
        rows = evaluate(customers, reference_date, state_path=args.state,
                        audit_path=args.audit, **extra)
    except DataError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    if args.command == "summary":
        counts = summarise(rows)
        width = max(len(s.value) for s in counts)
        for status, n in counts.items():
            print(f"{status.value.ljust(width)}  {n}")
        print(f"{'Total'.ljust(width)}  {sum(counts.values())}")
        return 0

    if args.status is not None:
        wanted = STATUS_CHOICES[args.status]
        rows = [r for r in rows if r.status is wanted]
        if not rows:
            print("No documents match.")
            return 0
    print(_format_table(rows))
    return 0
