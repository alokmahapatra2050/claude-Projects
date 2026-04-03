"""
Keyword-to-category mapping for expense classification.
Keywords are matched case-insensitively against the transaction description.
"""

# Each tuple: (keyword, category)
# Order matters — first match wins. Put more specific keywords before generic ones.
KEYWORD_CATEGORY_MAP = [
    # ── Home Loan EMI ──────────────────────────────────────────────────
    ("HOME LOAN",           "Home Loan EMI"),
    ("LOAN EMI",            "Home Loan EMI"),
    ("SBI HOME",            "Home Loan EMI"),

    # ── Education ──────────────────────────────────────────────────────
    ("SCHOOL FEE",          "Education"),
    ("SCHOOL",              "Education"),
    ("MOUNT",               "Education"),
    ("HERITAGE",            "Education"),
    ("VIPINDER",            "Education"),
    ("STATIONERY",          "Education"),

    # ── Grocery ────────────────────────────────────────────────────────
    ("DMART",               "Grocery"),
    ("BIGBASKET",           "Grocery"),
    ("ZEPTO",               "Grocery"),
    ("BLINKIT",             "Grocery"),
    ("SWIGGY INSTAMART",    "Grocery"),
    ("RELIANCE FRESH",      "Grocery"),
    ("JIOMART",             "Grocery"),
    ("GROCERY",             "Grocery"),
    ("VEGETABLES",          "Grocery"),

    # ── Travel ─────────────────────────────────────────────────────────
    ("PETROL",              "Travel"),
    ("FUEL",                "Travel"),
    ("HP PETRO",            "Travel"),
    ("IOCL",                "Travel"),
    ("INDIAN OIL",          "Travel"),
    ("OLA",                 "Travel"),
    ("UBER",                "Travel"),
    ("METRO",               "Travel"),

    # ── House Maintenance ──────────────────────────────────────────────
    ("WATER",               "House Maintenance"),
    ("ELECTRICITY",         "House Maintenance"),
    ("GAS BILL",            "House Maintenance"),
    ("IGL",                 "House Maintenance"),
    ("BSES",                "House Maintenance"),
    ("ARWA",                "House Maintenance"),
    ("REPAIR",              "House Maintenance"),
    ("PLUMBER",             "House Maintenance"),
    ("MAID",                "House Maintenance"),
    ("HOUSE HELP",          "House Maintenance"),

    # ── Medical ────────────────────────────────────────────────────────
    ("MEDICINE",            "Medical"),
    ("MEDICAL",             "Medical"),
    ("PHARMACY",            "Medical"),
    ("APOLLO",              "Medical"),
    ("HOSPITAL",            "Medical"),
    ("CLINIC",              "Medical"),
    ("NETMEDS",             "Medical"),
    ("1MG",                 "Medical"),

    # ── Entertainment ──────────────────────────────────────────────────
    ("NETFLIX",             "Entertainment"),
    ("TATAPLAY",            "Entertainment"),
    ("AMAZON PRIME",        "Entertainment"),
    ("HOTSTAR",             "Entertainment"),
    ("JIOCINEMA",           "Entertainment"),
    ("SPOTIFY",             "Entertainment"),

    # ── Telephone & Internet ──────────────────────────────────────────
    ("AIRTEL",              "Telephone & Internet"),
    ("JIOFIBER",            "Telephone & Internet"),
    ("BSNL",                "Telephone & Internet"),
    ("INTERNET",            "Telephone & Internet"),
    ("RECHARGE",            "Telephone & Internet"),
    ("BROADBAND",           "Telephone & Internet"),

    # ── Shopping ──────────────────────────────────────────────────────
    ("AMAZON",              "Shopping"),
    ("FLIPKART",            "Shopping"),
    ("MYNTRA",              "Shopping"),
    ("MEESHO",              "Shopping"),

    # ── Food (Outside) ────────────────────────────────────────────────
    # SWIGGY INSTAMART must be matched before SWIGGY (already above)
    ("SWIGGY",              "Food (Outside)"),
    ("ZOMATO",              "Food (Outside)"),
    ("RESTAURANT",          "Food (Outside)"),
    ("CAFE",                "Food (Outside)"),
    ("DHABA",               "Food (Outside)"),

    # ── AI Subscription ───────────────────────────────────────────────
    ("CLAUDE",              "AI Subscription"),
    ("OPENAI",              "AI Subscription"),
    ("CHATGPT",             "AI Subscription"),
    ("ANTHROPIC",           "AI Subscription"),
    ("CANVA",               "AI Subscription"),
    ("GEMINI",              "AI Subscription"),

    # ── BSG Donation ──────────────────────────────────────────────────
    ("BSG DONATION",        "BSG"),
    ("SOKA GAKKAI",         "BSG"),

    # ── Investment – SIP ──────────────────────────────────────────────
    ("SIP",                 "Investment - SIP"),
    ("MUTUAL FUND",         "Investment - SIP"),
    ("GROWW",               "Investment - SIP"),

    # ── Gifts ─────────────────────────────────────────────────────────
    ("GIFT",                "Gifts"),
    ("BIRTHDAY",            "Gifts"),

    # ── Income ────────────────────────────────────────────────────────
    ("SALARY",              "Income - Salary"),
    ("NEFT CR",             "Income - Transfer"),
    ("IMPS CR",             "Income - Transfer"),
]


def classify(description: str) -> str:
    """
    Return the category for a transaction description.

    Matches keywords case-insensitively. Returns 'Other' if no keyword matches.
    """
    upper = description.upper()
    for keyword, category in KEYWORD_CATEGORY_MAP:
        if keyword.upper() in upper:
            return category
    return "Other"
