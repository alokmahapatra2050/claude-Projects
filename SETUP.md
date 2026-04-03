# Expense Tracker — Setup Guide

## How it works

1. You paste a bank SMS / transaction message into the CLI.
2. **Claude** (AI) extracts: date, amount, merchant description, transaction type.
3. The description is matched against a keyword list to assign a **category**.
4. The row is appended to your **Google Sheet** — accessible from anywhere.

---

## Step 1 — Install Python dependencies

```bash
pip install -r requirements.txt
```

---

## Step 2 — Configure Anthropic API key

1. Sign in at <https://console.anthropic.com/> and create an API key.
2. Copy `.env.example` to `.env` and fill in your key:

```bash
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=sk-ant-...
```

---

## Step 3 — Set up Google Sheets access

### 3a. Create a Google Cloud project & enable APIs

1. Go to <https://console.cloud.google.com/> → **New Project**.
2. Enable **Google Sheets API** and **Google Drive API** for the project.

### 3b. Create a Service Account

1. IAM & Admin → **Service Accounts** → **Create Service Account**.
2. Give it any name (e.g., `expense-tracker`).
3. Skip optional role assignment → **Done**.
4. Click the service account → **Keys** tab → **Add Key** → **JSON**.
5. Download the JSON file. Save it somewhere safe (e.g., `~/keys/expense-tracker.json`).

### 3c. Create the Google Spreadsheet

1. Go to <https://sheets.google.com> → **New Spreadsheet**.
2. Name it "Expense Tracker" (or anything you like).
3. Copy the spreadsheet ID from the URL:
   ```
   https://docs.google.com/spreadsheets/d/  <<<THIS PART>>>  /edit
   ```

### 3d. Share the spreadsheet with the service account

1. In the spreadsheet, click **Share**.
2. Paste the service account email (looks like `name@project-id.iam.gserviceaccount.com`).
3. Give it **Editor** access → **Send**.

### 3e. Update `.env`

```
GOOGLE_CREDENTIALS_JSON=/path/to/expense-tracker.json
GOOGLE_SHEET_ID=your-spreadsheet-id
```

---

## Step 4 — Run

### Log a single message

```bash
python -m expense_tracker.main "Rs.2500 debited from A/c XXXX1234 at DMART STORE"
```

### Interactive mode (paste multiple messages)

```bash
python -m expense_tracker.main
```

You'll see a prompt. Paste any bank SMS, one per line. Press **Ctrl+D** (or **Ctrl+C**) to quit.

### View spending summary

```bash
python -m expense_tracker.main --summary
```

---

## Google Sheet columns

| Column | Content |
|--------|---------|
| A | Date (YYYY-MM-DD) |
| B | Description (merchant) |
| C | Amount |
| D | Type (debit / credit) |
| E | **Category** |
| F | Account (last 4 digits) |
| G | Available Balance |
| H | Raw Message |
| I | Logged At (UTC) |

---

## Sample bank messages that work

```
Dear Customer, Rs.5,000.00 has been debited from A/c XXXX1234 on 01-Apr-2026
to DMART STORE. Available Bal: Rs.42,500.00.

INR 2500.00 paid to ZOMATO ORDER via UPI on 02-Apr-2026. A/c XXXX5678.

Your salary of Rs.85,000.00 has been credited to A/c XXXX9012 on 01-Apr-2026.

EMI of Rs.28,000 debited from your account towards HOME LOAN. Ref: HDFC123456.

Rs.999 debited for NETFLIX subscription renewal. A/c XXXX3456.
```

---

## Customising categories

Edit `expense_tracker/categories.py` to add, rename, or reorder keywords.
The first matching keyword wins, so put more specific keywords above generic ones.
