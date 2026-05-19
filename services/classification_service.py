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
    
    
    expense_type = "OpEx" 
    if any(kw in combined_text for kw in CAPEX_KEYWORDS):
        expense_type = "CapEx"
    elif any(kw in combined_text for kw in OPEX_KEYWORDS):
        expense_type = "OpEx"

    
    ledger_category = "Miscellaneous"
    
    
    if any(kw in combined_text for kw in ["motors", "royal enfield", "tvs service", "service centre", "service center", "autolink", "vehicle service", "skoda", "maruti", "honda service", "yamaha service"]):
        ledger_category = "Repairs & Maintenance"
        expense_type = "OpEx"  # Vehicle service is always OpEx, not CapEx
    
    elif any(kw in combined_text for kw in ["laptop", "macbook", "thinkpad", "desktop computer", "monitor", "server", "workstation"]):
        ledger_category = "IT Hardware"
    
    elif any(kw in combined_text for kw in ["iphone", "smartphone", "galaxy", "mobile phone", "android phone", "television", " tv ", "air conditioner", "refrigerator", "washing machine", "headphone", "earphone"]):
        ledger_category = "Electronics"
    
    elif any(kw in combined_text for kw in ["shirt", "t-shirt", "jeans", "kurta", "saree", "clothing", "apparel", "footwear", "silk", "cotton", "raymond", "myntra"]):
        ledger_category = "Clothing & Apparel"
    
    elif any(kw in combined_text for kw in ["electricity", "power supply", "energy bill", "vidyut", "tneb", "wbsedcl", "upcl", "kseb", "mseb"]):
        ledger_category = "Utilities"
    
    elif any(kw in combined_text for kw in ["internet", "broadband", "telecom", "airtel", "jio", "bsnl", "fiber", "fibernet"]):
        ledger_category = "Telecom"
   
    elif any(kw in combined_text for kw in ["cab", "ola", "uber", "makemytrip", "irctc", "flight", "indigo", "spicejet", "vistara", "rapido", "redbus", "goibibo"]):
        ledger_category = "Travel & Transport"
   
    elif any(kw in combined_text for kw in ["subscription", "saas", "cloud", "hosting", "software license", "zoom", "adobe", "domain", "github", "notion", "figma"]):
        ledger_category = "Software & SaaS"
    
    elif any(kw in combined_text for kw in ["consulting", "maintenance contract", "amc", "audit", "legal", "chartered accountant", "ca services"]):
        ledger_category = "Professional Services"
    
    elif any(kw in combined_text for kw in ["chair", "desk", "table", "furniture", "cabinet", "sofa", "shelf"]):
        ledger_category = "Furniture"

    
    inferred_due_date = None
    if not data.get("due_date") and data.get("invoice_date"):
        try:
            from datetime import datetime, timedelta
            inv_date = datetime.strptime(data["invoice_date"], "%Y-%m-%d")
            inferred_due_date = (inv_date + timedelta(days=30)).strftime("%Y-%m-%d")
        except ValueError:
            pass 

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
