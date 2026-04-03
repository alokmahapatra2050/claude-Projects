"""
Parse bank SMS / transaction messages using Claude API.

Claude extracts structured fields (date, amount, description, transaction type)
from raw text messages, handling diverse bank SMS formats automatically.
"""

import json
import os
import anthropic

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "ANTHROPIC_API_KEY is not set. "
                "Add it to your .env file or export it in your shell."
            )
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


SYSTEM_PROMPT = """You are a bank SMS parser. Extract transaction details from the raw message and return ONLY a JSON object with these exact keys:

- "date": transaction date as "YYYY-MM-DD" (use today's date if not found)
- "amount": transaction amount as a number (no currency symbols, no commas)
- "description": merchant name or brief description (max 60 chars, uppercase)
- "type": "debit" or "credit"
- "account": last 4 digits of account number if visible, else null
- "balance": available balance as a number if mentioned, else null

Rules:
- For income (salary, NEFT credit, IMPS credit) set type to "credit"
- For all payments/purchases set type to "debit"
- If the message is not a bank transaction, return {"error": "not a transaction"}
- Return ONLY the JSON object, no explanation, no markdown fences."""


def parse_message(raw_message: str) -> dict:
    """
    Send raw_message to Claude and return a parsed transaction dict.

    Returns a dict with keys: date, amount, description, type, account, balance
    On failure or non-transaction input, raises ValueError.
    """
    client = _get_client()

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=512,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": raw_message.strip()}
        ],
    )

    # Extract text from response
    text = ""
    for block in response.content:
        if block.type == "text":
            text = block.text.strip()
            break

    # Strip markdown fences if Claude added them despite instructions
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(
            line for line in lines
            if not line.startswith("```")
        ).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Claude returned non-JSON response: {text!r}") from exc

    if "error" in data:
        raise ValueError(f"Not a bank transaction: {data['error']}")

    # Validate required fields
    required = {"date", "amount", "description", "type"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"Parsed result missing fields: {missing}. Got: {data}")

    # Coerce amount to float
    try:
        data["amount"] = float(data["amount"])
    except (TypeError, ValueError):
        raise ValueError(f"Invalid amount in parsed result: {data.get('amount')!r}")

    return data
