# Elimai.ai Internship: Expense Management AI Tool

This is a production-grade backend system for processing vendor invoice PDFs and converting them into structured, accounting-ready JSON using FastAPI, Grok (xAI), and PyMuPDF.

## Setup & Installation

```bash
git clone <repo>
cd expense_ai
python -m venv venv
source venv/bin/activate   # Windows: venv\\Scripts\\activate
pip install -r requirements.txt
```

## Environment Setup

Create a `.env` file in the root of the project:
```
XAI_API_KEY=your_xai_api_key_here
```
Get your Grok API key at: https://console.x.ai/

*(Note: Ensure you are using a valid xAI API key, not a Groq key. Groq keys start with `gsk_` and will cause authentication errors if sent to the xAI API).*

## Running the Server

```bash
uvicorn main:app --reload --port 8000
```

## Testing with Sample Invoices

```bash
# Single invoice
curl -X POST http://localhost:8000/process-invoices \
  -F "files=@sample_invoices/443274541-Amazon-Invoice-pdf.pdf"

# Multiple invoices at once
curl -X POST http://localhost:8000/process-invoices \
  -F "files=@sample_invoices/443274541-Amazon-Invoice-pdf.pdf" \
  -F "files=@sample_invoices/21_missing_gstin_edge.pdf" \
  -F "files=@sample_invoices/22_future_dated_edge.pdf"
```

## API Docs

Visit `http://localhost:8000/docs` for the Swagger UI documentation.

## AI Usage

- **Grok Prompt Engineering**: AI was used to build robust extraction prompts for `grok-2-1212`, forcing the model to adhere strictly to the JSON schema and rules.
- **OCR Implementation**: We use `grok-2-vision-1212` for multimodal OCR because it handles multi-page PDFs natively, interprets inconsistent Indian invoice layouts better than simple regex or traditional OCR tools, and natively integrates with our pipeline.
- **Manual Implementation**: All data validation logic (tax computation checks, dates, GSTIN formatting), classification rules (OpEx vs CapEx mapping), and strict duplicate detection (SQLite) were written manually to ensure deterministic, rule-based execution.
