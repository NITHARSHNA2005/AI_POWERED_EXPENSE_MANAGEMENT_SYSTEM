import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

CAPEX_KEYWORDS = [
    "laptop", "computer", "server", "hardware", "machinery", "equipment",
    "phone", "mobile", "iphone", "samsung", "television", "tv", "printer",
    "vehicle", "air conditioner", "refrigerator", "furniture", "fixture",
    "capital", "asset", "purchase of"
]

OPEX_KEYWORDS = [
    "subscription", "saas", "software license", "monthly", "annual plan",
    "electricity", "internet", "broadband", "utility", "maintenance",
    "service", "consulting", "repair", "rent", "cab", "travel", "fuel",
    "mobile recharge", "cloud", "hosting", "amc"
]

def classify_expense(data: Dict[str, Any]) -> Dict[str, Any]:
    vendor_name = (data.get("vendor_name") or "").lower()
    line_items = data.get("line_items") or []
    
    combined_text = vendor_name + " " + " ".join([(item.get("description") or "").lower() for item in line_items])
    
    # 1. OpEx vs CapEx
    expense_type = "OpEx" # default
    if any(kw in combined_text for kw in CAPEX_KEYWORDS):
        expense_type = "CapEx"
    elif any(kw in combined_text for kw in OPEX_KEYWORDS):
        expense_type = "OpEx"

    # 2. Ledger Category
    ledger_category = "Miscellaneous"
    if any(kw in combined_text for kw in ["electricity", "power", "energy"]):
        ledger_category = "Utilities"
    elif any(kw in combined_text for kw in ["cab", "ola", "uber", "travel", "makemytrip", "irctc", "flight"]):
        ledger_category = "Travel & Transport"
    elif any(kw in combined_text for kw in ["subscription", "saas", "cloud", "hosting", "software"]):
        ledger_category = "Software & SaaS"
    elif any(kw in combined_text for kw in ["consulting", "service", "maintenance", "repair", "amc"]):
        ledger_category = "Professional Services"
    elif any(kw in combined_text for kw in ["laptop", "computer", "server", "phone", "mobile", "tv", "samsung", "hp", "apple"]):
        ledger_category = "IT Hardware" if expense_type == "CapEx" else "Electronics"
    elif any(kw in combined_text for kw in ["internet", "broadband", "telecom", "airtel", "jio", "bsnl"]):
        ledger_category = "Telecom"

    # 3. Inferred Attributes
    inferred_due_date = None
    if not data.get("due_date") and data.get("invoice_date"):
        try:
            from datetime import datetime, timedelta
            inv_date = datetime.strptime(data["invoice_date"], "%Y-%m-%d")
            inferred_due_date = (inv_date + timedelta(days=30)).strftime("%Y-%m-%d")
        except ValueError:
            pass # Invalid date format

    tax_applicable = bool(data.get("is_gst_invoice"))
    
    grand_total = data.get("grand_total") or 0.0
    missing_gstin_high_value = False
    if not data.get("vendor_gstin") and grand_total > 5000:
        missing_gstin_high_value = True

    return {
        "expense_type": expense_type,
        "ledger_category": ledger_category,
        "tax_applicable": tax_applicable,
        "inferred_due_date": inferred_due_date,
        "missing_gstin_high_value": missing_gstin_high_value
    }
