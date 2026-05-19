# AI-Powered Expense Management System

A production-grade backend system for processing vendor invoice PDFs and converting them into structured, accounting-ready JSON. Designed as a take-home assessment for the Elimai.ai Internship.

## Overview
This system acts as the core backend for an expense management platform (similar to Ramp). It accepts batch uploads of invoice PDFs, performs robust OCR using multimodal LLMs, extracts structured intelligence, and runs comprehensive India-specific tax, date, and duplicate validations. 

### Key Features
* **Concurrent Processing:** Built with FastAPI and `asyncio.gather` to handle multiple invoice uploads simultaneously.
* **Intelligent Data Extraction:** Utilizes `grok-4.3` (xAI's multimodal model) to convert raw PyMuPDF images directly into strict Pydantic-validated JSON.
* **Smart Classification:** Automatically classifies expenses into OpEx vs CapEx and maps them to intelligent ledger categories (e.g., IT Hardware, Travel, Telecom) using prioritized keyword matching.
* **India-Specific Validations:** 
  * Validates GST math logic (CGST, SGST, IGST vs Total Tax).
  * Flags missing GSTINs/PANs on taxable invoices.
  * Checks for stale invoices (older than 180 days) or future-dated anomalies.
* **Idempotent Duplicate Detection:** Persists normalized invoice metadata using SQLite to prevent duplicate invoice processing.

## Dataset & Testing (25+ Invoices)
The `sample_invoices` directory contains a robust dataset of **over 25 real-world invoices** compiled from various sources, including real documents manually collected from **Scribd**. 

The dataset is intentionally diverse to stress-test the OCR and validation logic:
- **Formats:** Scanned images, digitally generated PDFs, and multi-page documents (e.g., 3-page Ola receipts).
- **Tax Structures:** Invoices with CGST/SGST, IGST, and zero-tax invoices.
- **Edge Cases:** Includes specifically gathered invoices that intentionally break math logic, miss GSTIN fields, or contain future/stale dates to prove the validation engine's accuracy.

## AI Usage & Pinpointing
As per the assessment guidelines, AI was primarily used for brainstorming the overall system architecture and generating some boilerplate code.
Where AI was specifically used for coding:

services/extraction_service.py and services/ocr_service.py — In these two files, AI was used to help me to write the instruction text (called a "prompt") that gets sent to the Grok AI model. This instruction tells Grok exactly what invoice fields to extract and forces it to always return the output as clean JSON.

Why AI help was needed here:
Without a carefully written instruction, the Grok model would sometimes return responses like "Sure! Here is the data..." with extra text and formatting symbols around the JSON. This breaks the code because the JSON parser cannot read it.

## Setup & Installation

```bash
# 1. Clone repository
git clone https://github.com/NITHARSHNA2005/AI_POWERED_EXPENSE_MANAGEMENT_SYSTEM.git
cd expense_ai

# 2. Setup Virtual Environment
python3 -m venv venv
source venv/bin/activate

# 3. Install Dependencies
pip install -r requirements.txt
```

## Environment Setup
Create a `.env` file in the root directory and add your xAI API key:
```env
XAI_API_KEY=your_xai_api_key_here
```
*(Note: Requires active billing credits on x.ai console to function)*

## Running the Server
```bash
uvicorn main:app --reload --port 8000
```

## Usage Example
You can test the API using `curl`. Because the backend supports concurrent processing, you can pass multiple files at once.

```bash
curl -X POST http://localhost:8000/process-invoices \
  -F "files=@sample_invoices/99220401-FutureTech-Invoice.pdf" \
  -F "files=@sample_invoices/443274541-Amazon-Invoice-pdf.pdf"
```

To run a batch test against all invoices in the dataset, use the provided script:
```bash
python test_all.py
```
This will generate an `all_results.json` file containing the validation outputs for all 25+ invoices.
