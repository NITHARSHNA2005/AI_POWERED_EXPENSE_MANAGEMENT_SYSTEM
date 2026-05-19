import re
from datetime import datetime, timedelta
from typing import Dict, Any

def check_gst_mismatch(data: Dict[str, Any]) -> Dict[str, Any]:
    mismatches = []
    has_mismatch = False
    
    # CHECK 1: Overall total mismatch (taxable + all taxes = grand total)
    subtotal = data.get("subtotal") or 0.0
    total_cgst = data.get("total_cgst") or 0.0
    total_sgst = data.get("total_sgst") or 0.0
    total_igst = data.get("total_igst") or 0.0
    grand_total = data.get("grand_total") or 0.0
    
    if subtotal > 0 and grand_total > 0:
        expected_total = subtotal + total_cgst + total_sgst + total_igst
        if abs(expected_total - grand_total) > 2.0:  # ±2 tolerance for rounding
            mismatches.append(
                f"Overall mismatch: expected ₹{expected_total:.2f} but found ₹{grand_total:.2f} (delta ₹{abs(expected_total - grand_total):.2f})"
            )
            has_mismatch = True
    
    # CHECK 2: Line-item level GST math (with ±2 tolerance for rounding/discounts)
    line_items = data.get("line_items") or []
    for idx, item in enumerate(line_items):
        taxable = item.get("taxable_amount") or 0.0
        if taxable == 0:
            continue  # Skip lines with no taxable amount
        
        # CGST check
        cgst_rate = item.get("cgst_rate") or 0.0
        cgst_amt = item.get("cgst_amount") or 0.0
        expected_cgst = taxable * (cgst_rate / 100.0)
        if abs(expected_cgst - cgst_amt) > 2.0:
            mismatches.append(f"Line {idx+1}: CGST expected ₹{expected_cgst:.2f}, found ₹{cgst_amt:.2f}")
            has_mismatch = True
            
        # SGST check
        sgst_rate = item.get("sgst_rate") or 0.0
        sgst_amt = item.get("sgst_amount") or 0.0
        expected_sgst = taxable * (sgst_rate / 100.0)
        if abs(expected_sgst - sgst_amt) > 2.0:
            mismatches.append(f"Line {idx+1}: SGST expected ₹{expected_sgst:.2f}, found ₹{sgst_amt:.2f}")
            has_mismatch = True
            
        # IGST check
        igst_rate = item.get("igst_rate") or 0.0
        igst_amt = item.get("igst_amount") or 0.0
        expected_igst = taxable * (igst_rate / 100.0)
        if abs(expected_igst - igst_amt) > 2.0:
            mismatches.append(f"Line {idx+1}: IGST expected ₹{expected_igst:.2f}, found ₹{igst_amt:.2f}")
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
            if inv_date < today - timedelta(days=180):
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
