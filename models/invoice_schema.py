from pydantic import BaseModel
from typing import List, Optional, Any

class LineItem(BaseModel):
    description: str
    hsn_sac_code: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    taxable_amount: Optional[float] = None
    cgst_rate: Optional[float] = None
    cgst_amount: Optional[float] = None
    sgst_rate: Optional[float] = None
    sgst_amount: Optional[float] = None
    igst_rate: Optional[float] = None
    igst_amount: Optional[float] = None
    total: Optional[float] = None

class Classification(BaseModel):
    expense_type: str
    ledger_category: str
    tax_applicable: bool
    inferred_due_date: Optional[str] = None
    missing_gstin_high_value: bool

class InvoiceData(BaseModel):
    vendor_name: Optional[str] = None
    vendor_address: Optional[str] = None
    vendor_gstin: Optional[str] = None
    vendor_pan: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    place_of_supply: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_gstin: Optional[str] = None
    line_items: List[LineItem] = []
    subtotal: Optional[float] = None
    total_cgst: Optional[float] = None
    total_sgst: Optional[float] = None
    total_igst: Optional[float] = None
    total_tax: Optional[float] = None
    grand_total: Optional[float] = None
    currency: str = "INR"
    payment_mode: Optional[str] = None
    invoice_type: str = "Unknown"
    is_gst_invoice: bool = False
    notes: Optional[str] = None
    classification: Optional[Classification] = None

class Validations(BaseModel):
    gst_mismatch: bool = False
    mismatch_details: List[str] = []
    missing_vendor_gstin: bool = False
    missing_vendor_pan: bool = False
    gstin_format_valid: Optional[bool] = None
    future_dated: bool = False
    stale_invoice: bool = False
    overdue: bool = False
    total_mismatch: bool = False
    expected_total: Optional[float] = None
    found_total: Optional[float] = None
    invalid_gst_combination: bool = False
    is_duplicate: bool = False
    duplicate_of_id: Optional[int] = None

class InvoiceResult(BaseModel):
    filename: str
    status: str
    data: Optional[InvoiceData] = None
    validations: Optional[Validations] = None
    errors: List[str] = []

class ProcessInvoicesResponse(BaseModel):
    processed_count: int
    results: List[InvoiceResult]
