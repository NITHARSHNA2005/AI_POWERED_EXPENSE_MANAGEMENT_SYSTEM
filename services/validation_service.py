import re
from datetime import datetime, timedelta
from typing import Dict, Any

def check_gst_mismatch(data: Dict[str, Any]) -> Dict[str, Any]:
    mismatches = []
    has_mismatch = False
    
    line_items = data.get("line_items") or []
    computed_sum = 0.0
    
    for idx, item in enumerate(line_items):
        taxable = item.get("taxable_amount") or 0.0
        
        # CGST
        cgst_rate = item.get("cgst_rate") or 0.0
        cgst_amt = item.get("cgst_amount") or 0.0
        if abs(taxable * (cgst_rate / 100.0) - cgst_amt) > 1.0:
            mismatches.append(f"Line {idx+1}: CGST mismatch")
            has_mismatch = True
            
        # SGST
        sgst_rate = item.get("sgst_rate") or 0.0
        sgst_amt = item.get("sgst_amount") or 0.0
        if abs(taxable * (sgst_rate / 100.0) - sgst_amt) > 1.0:
            mismatches.append(f"Line {idx+1}: SGST mismatch")
            has_mismatch = True
            
        # IGST
        igst_rate = item.get("igst_rate") or 0.0
        igst_amt = item.get("igst_amount") or 0.0
        if abs(taxable * (igst_rate / 100.0) - igst_amt) > 1.0:
            mismatches.append(f"Line {idx+1}: IGST mismatch")
            has_mismatch = True
            
        computed_sum += item.get("total") or 0.0
        
    grand_total = data.get("grand_total") or 0.0
    if line_items and abs(computed_sum - grand_total) > 2.0:
        mismatches.append("Sum of line items total mismatches grand total")
        has_mismatch = True

    return {
        "gst_mismatch": has_mismatch,
        "mismatch_details": mismatches
    }

def check_missing_tax_ids(data: Dict[str, Any]) -> Dict[str, bool]:
    res = {"missing_vendor_gstin": False, "missing_vendor_pan": False}
    if data.get("is_gst_invoice"):
        if not data.get("vendor_gstin"):
            res["missing_vendor_gstin"] = True
        if not data.get("vendor_pan"):
            res["missing_vendor_pan"] = True
    return res

def validate_gstin_format(gstin: str) -> bool:
    if not gstin:
        return False
    pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
    return bool(re.match(pattern, gstin.upper()))

def check_date_anomalies(data: Dict[str, Any]) -> Dict[str, bool]:
    today = datetime.today()
    res = {"future_dated": False, "stale_invoice": False, "overdue": False}
    
    invoice_date_str = data.get("invoice_date")
    if invoice_date_str:
        try:
            inv_date = datetime.strptime(invoice_date_str, "%Y-%m-%d")
            if inv_date > today:
                res["future_dated"] = True
            if inv_date < today - timedelta(days=365):
                res["stale_invoice"] = True
        except ValueError:
            pass
            
    due_date_str = data.get("due_date")
    if due_date_str:
        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            if due_date < today:
                res["overdue"] = True
        except ValueError:
            pass
            
    return res

def check_total_sanity(data: Dict[str, Any]) -> Dict[str, Any]:
    subtotal = data.get("subtotal") or 0.0
    total_tax = data.get("total_tax") or 0.0
    grand_total = data.get("grand_total") or 0.0
    
    computed_total = subtotal + total_tax
    mismatch = False
    if abs(computed_total - grand_total) > 5.0:
        mismatch = True
        
    return {
        "total_mismatch": mismatch,
        "expected_total": computed_total if mismatch else None,
        "found_total": grand_total if mismatch else None
    }

def check_cgst_sgst_igst_rule(data: Dict[str, Any]) -> Dict[str, bool]:
    igst = data.get("total_igst") or 0.0
    cgst = data.get("total_cgst") or 0.0
    sgst = data.get("total_sgst") or 0.0
    
    invalid = False
    if igst > 0 and (cgst > 0 or sgst > 0):
        invalid = True
        
    return {"invalid_gst_combination": invalid}

def run_all_validations(data: Dict[str, Any]) -> Dict[str, Any]:
    gstin = data.get("vendor_gstin")
    return {
        **check_gst_mismatch(data),
        **check_missing_tax_ids(data),
        **check_date_anomalies(data),
        **check_total_sanity(data),
        **check_cgst_sgst_igst_rule(data),
        "gstin_format_valid": validate_gstin_format(gstin) if gstin else None
    }
