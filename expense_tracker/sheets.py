"""
Google Sheets integration for the expense tracker.

Uses gspread with a service account JSON key file.
The spreadsheet is identified by GOOGLE_SHEET_ID in the environment.

Sheet layout (all in the first worksheet "Expenses"):
  A: Date (YYYY-MM-DD)
  B: Description
  C: Amount
  D: Type (debit/credit)
  E: Category
  F: Account (last 4 digits)
  G: Balance (available balance after txn)
  H: Raw Message
  I: Logged At (timestamp when row was added)
"""

import os
from datetime import datetime, timezone

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
]

HEADER_ROW = [
    "Date", "Description", "Amount", "Type",
    "Category", "Account", "Balance", "Raw Message", "Logged At",
]

_worksheet = None


def _get_worksheet():
    """Return (and cache) the 'Expenses' worksheet, creating it if needed."""
    global _worksheet
    if _worksheet is not None:
        return _worksheet

    creds_path = os.environ.get("GOOGLE_CREDENTIALS_JSON")
    sheet_id = os.environ.get("GOOGLE_SHEET_ID")

    if not creds_path:
        raise EnvironmentError(
            "GOOGLE_CREDENTIALS_JSON is not set. "
            "Set it to the path of your service account JSON key file."
        )
    if not sheet_id:
        raise EnvironmentError(
            "GOOGLE_SHEET_ID is not set. "
            "Set it to the ID of your Google Spreadsheet "
            "(the long string in the sheet URL)."
        )

    creds = Credentials.from_service_account_file(creds_path, scopes=SCOPES)
    gc = gspread.authorize(creds)

    spreadsheet = gc.open_by_key(sheet_id)

    # Use or create "Expenses" worksheet
    try:
        ws = spreadsheet.worksheet("Expenses")
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(title="Expenses", rows=1000, cols=10)

    # Add header row if the sheet is empty
    existing = ws.get_all_values()
    if not existing:
        ws.append_row(HEADER_ROW, value_input_option="RAW")

    _worksheet = ws
    return ws


def log_transaction(parsed: dict, category: str, raw_message: str) -> int:
    """
    Append one transaction row to the Google Sheet.

    Args:
        parsed:      dict from parser.parse_message()
        category:    string from categories.classify()
        raw_message: original SMS/message text

    Returns:
        The 1-based row number where the data was written.
    """
    ws = _get_worksheet()

    logged_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    row = [
        parsed.get("date", ""),
        parsed.get("description", ""),
        parsed.get("amount", ""),
        parsed.get("type", ""),
        category,
        parsed.get("account") or "",
        parsed.get("balance") or "",
        raw_message.strip(),
        logged_at,
    ]

    ws.append_row(row, value_input_option="USER_ENTERED")

    # Return the row index of the newly added row
    return len(ws.get_all_values())


def get_summary() -> dict:
    """
    Return a quick summary: total debit, total credit, and per-category totals.
    """
    ws = _get_worksheet()
    rows = ws.get_all_records()  # list of dicts keyed by header

    summary = {"total_debit": 0.0, "total_credit": 0.0, "by_category": {}}

    for row in rows:
        try:
            amount = float(str(row.get("Amount", 0)).replace(",", "") or 0)
        except ValueError:
            continue

        txn_type = str(row.get("Type", "")).lower()
        category = str(row.get("Category", "Other"))

        if txn_type == "debit":
            summary["total_debit"] += amount
            summary["by_category"][category] = (
                summary["by_category"].get(category, 0.0) + amount
            )
        elif txn_type == "credit":
            summary["total_credit"] += amount

    return summary
