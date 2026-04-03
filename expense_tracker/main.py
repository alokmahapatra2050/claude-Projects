"""
Expense Tracker — CLI entry point.

Usage:
    # Log a single transaction message (paste directly):
    python -m expense_tracker.main "Rs.2500 debited from A/c XXXX1234 at DMART STORE"

    # Interactive mode (reads messages one by one until EOF / Ctrl+C):
    python -m expense_tracker.main

    # Show a spending summary:
    python -m expense_tracker.main --summary
"""

import sys
import os
import argparse
from dotenv import load_dotenv

load_dotenv()  # Load .env file if present

from expense_tracker.parser import parse_message
from expense_tracker.categories import classify
from expense_tracker.sheets import log_transaction, get_summary


def _format_inr(amount: float) -> str:
    return f"₹{amount:,.2f}"


def _process_message(raw: str) -> None:
    """Parse, classify, and log one transaction message."""
    print(f"\n📨  Message received:\n    {raw}\n")

    try:
        parsed = parse_message(raw)
    except ValueError as exc:
        print(f"⚠️   Skipped: {exc}")
        return

    category = classify(parsed["description"])

    print(f"📋  Parsed:")
    print(f"    Date        : {parsed['date']}")
    print(f"    Description : {parsed['description']}")
    print(f"    Amount      : {_format_inr(parsed['amount'])}")
    print(f"    Type        : {parsed['type'].upper()}")
    print(f"    Category    : {category}")
    if parsed.get("account"):
        print(f"    Account     : XXXX{parsed['account']}")
    if parsed.get("balance"):
        print(f"    Balance     : {_format_inr(float(parsed['balance']))}")

    row = log_transaction(parsed, category, raw)
    print(f"\n✅  Logged to Google Sheet (row {row})")


def _show_summary() -> None:
    """Print a category-wise spending summary from the sheet."""
    print("\n📊  Expense Summary\n" + "─" * 40)
    try:
        summary = get_summary()
    except Exception as exc:
        print(f"❌  Could not fetch summary: {exc}")
        return

    print(f"  Total Debit  : {_format_inr(summary['total_debit'])}")
    print(f"  Total Credit : {_format_inr(summary['total_credit'])}")
    net = summary["total_credit"] - summary["total_debit"]
    print(f"  Net          : {_format_inr(net)}")

    if summary["by_category"]:
        print("\n  Category Breakdown (Debits):")
        sorted_cats = sorted(
            summary["by_category"].items(), key=lambda x: x[1], reverse=True
        )
        for cat, amt in sorted_cats:
            print(f"    {cat:<30} {_format_inr(amt)}")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI-powered expense tracker backed by Google Sheets."
    )
    parser.add_argument(
        "message",
        nargs="?",
        help="Bank SMS / transaction message to log (optional; reads from stdin if omitted).",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show a spending summary from the Google Sheet and exit.",
    )
    args = parser.parse_args()

    if args.summary:
        _show_summary()
        return

    if args.message:
        _process_message(args.message)
    else:
        print("Expense Tracker — paste transaction messages, one per line.")
        print("Press Ctrl+C or Ctrl+D (EOF) to quit.\n")
        try:
            while True:
                try:
                    raw = input("Message > ").strip()
                except EOFError:
                    break
                if raw:
                    _process_message(raw)
        except KeyboardInterrupt:
            pass
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
