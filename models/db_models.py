from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
import datetime

class ProcessedInvoice(Base):
    __tablename__ = "processed_invoices"

    id = Column(Integer, primary_key=True, index=True)
    vendor_name = Column(String, index=True)
    invoice_number = Column(String, index=True)
    grand_total = Column(Float)
    invoice_date = Column(String) # Storing as string YYYY-MM-DD
    vendor_gstin = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
