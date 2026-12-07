"""Command-line interface: ``python -m kyc_tracker list``.

This is the only place that reads today's date, and only when
``--reference-date`` is omitted; the date is then passed on explicitly.
"""

import argparse
import sys
from datetime import date

from .models import parse_iso_date
from .service import Row, evaluate
from .store import DataError, load_customers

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
    sub.add_parser("list", parents=[_common_options()], help="list documents with status")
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


def main(argv=None, *, today: date | None = None) -> int:
    args = _build_parser().parse_args(argv)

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

    rows = evaluate(customers, reference_date)
    print(_format_table(rows))
    return 0
