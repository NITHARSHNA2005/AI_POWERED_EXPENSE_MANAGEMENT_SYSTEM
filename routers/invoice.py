import asyncio
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session

from database import get_db
from models.invoice_schema import ProcessInvoicesResponse, InvoiceResult
from utils.pdf_utils import pdf_to_base64_images
from services.ocr_service import extract_raw_text_from_images
from services.extraction_service import extract_structured_data
from services.classification_service import classify_expense
from services.validation_service import run_all_validations
from services.duplicate_service import check_duplicate_and_insert

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB

async def process_single_invoice(file: UploadFile, db: Session) -> dict:
    filename = file.filename
    try:
        # 1. File size check
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            return {"filename": filename, "status": "failed", "errors": ["File size exceeds 20MB limit"]}
            
        # 2. PDF -> base64 images
        logger.info(f"[{filename}] Converting PDF to images...")
        pages_base64 = pdf_to_base64_images(contents)
        if not pages_base64:
            return {"filename": filename, "status": "failed", "errors": ["Failed to render PDF pages"]}
            
        # 3. OCR (Images -> Text)
        logger.info(f"[{filename}] Extracting raw text via OCR...")
        raw_text = extract_raw_text_from_images(pages_base64)
        if not raw_text:
            return {"filename": filename, "status": "failed", "errors": ["OCR failed to extract text"]}
            
        # 4. Extraction (Text -> JSON)
        logger.info(f"[{filename}] Extracting structured data...")
        structured_data = extract_structured_data(raw_text)
        if structured_data.get("extraction_status") in ("failed", "partial"):
            return {"filename": filename, "status": "failed", "errors": [structured_data.get("error", "Extraction failed")]}
            
        # 5. Classification
        logger.info(f"[{filename}] Classifying expense...")
        classification = classify_expense(structured_data)
        structured_data["classification"] = classification
        
        # 6. Validations
        logger.info(f"[{filename}] Running validations...")
        validations = run_all_validations(structured_data)
        
        # 7. Duplicate Check
        logger.info(f"[{filename}] Checking for duplicates...")
        dup_info = check_duplicate_and_insert(db, structured_data)
        validations.update(dup_info)
        
        return {
            "filename": filename,
            "status": "success",
            "data": structured_data,
            "validations": validations,
            "errors": []
        }
    except Exception as e:
        logger.error(f"[{filename}] Processing failed: {e}")
        return {"filename": filename, "status": "failed", "errors": [str(e)]}

@router.post("/process-invoices", response_model=ProcessInvoicesResponse)
async def process_invoices(files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
        
    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"File {file.filename} is not a PDF")

    # Process all files concurrently
    tasks = [process_single_invoice(f, db) for f in files]
    results = await asyncio.gather(*tasks)
    
    return {
        "processed_count": len(results),
        "results": results
    }
