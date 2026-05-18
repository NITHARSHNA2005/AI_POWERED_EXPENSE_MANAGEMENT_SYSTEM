from sqlalchemy.orm import Session
from models.db_models import ProcessedInvoice
import logging

logger = logging.getLogger(__name__)

def check_duplicate_and_insert(db: Session, data: dict) -> dict:
    """
    Check if invoice is a duplicate based on:
    1. vendor_name (normalized)
    2. invoice_number
    3. grand_total (within ±1)
    4. invoice_date (exact match)
    
    If not duplicate, insert it into DB.
    Returns {"is_duplicate": bool, "duplicate_of_id": int | None}
    """
    vendor_name = data.get("vendor_name")
    invoice_number = data.get("invoice_number")
    grand_total = data.get("grand_total")
    invoice_date = data.get("invoice_date")
    vendor_gstin = data.get("vendor_gstin")

    if not all([vendor_name, invoice_number, grand_total is not None, invoice_date]):
        # Can't reliably check duplicate without these fields
        return {"is_duplicate": False, "duplicate_of_id": None}

    normalized_vendor = str(vendor_name).strip().lower()
    normalized_invoice = str(invoice_number).strip().lower()

    # Query existing
    existing = db.query(ProcessedInvoice).filter(
        ProcessedInvoice.invoice_date == invoice_date
    ).all()

    for record in existing:
        if record.vendor_name and record.invoice_number and record.grand_total is not None:
            if (record.vendor_name.strip().lower() == normalized_vendor and
                record.invoice_number.strip().lower() == normalized_invoice and
                abs(record.grand_total - grand_total) <= 1.0):
                
                logger.info(f"Duplicate found for invoice {invoice_number} from {vendor_name}")
                return {"is_duplicate": True, "duplicate_of_id": record.id}

    # Not a duplicate, insert
    new_record = ProcessedInvoice(
        vendor_name=vendor_name,
        invoice_number=invoice_number,
        grand_total=grand_total,
        invoice_date=invoice_date,
        vendor_gstin=vendor_gstin
    )
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    return {"is_duplicate": False, "duplicate_of_id": None}
