import os
import json
import logging
import re
from openai import OpenAI

logger = logging.getLogger(__name__)

JSON_SCHEMA_STRING = """{
  "vendor_name": "string or null",
  "vendor_address": "string or null",
  "vendor_gstin": "string or null",
  "vendor_pan": "string or null",
  "invoice_number": "string or null",
  "invoice_date": "YYYY-MM-DD or null",
  "due_date": "YYYY-MM-DD or null",
  "place_of_supply": "string or null",
  "buyer_name": "string or null",
  "buyer_gstin": "string or null",
  "line_items": [
    {
      "description": "string",
      "hsn_sac_code": "string or null",
      "quantity": number_or_null,
      "unit_price": number_or_null,
      "taxable_amount": number_or_null,
      "cgst_rate": number_or_null,
      "cgst_amount": number_or_null,
      "sgst_rate": number_or_null,
      "sgst_amount": number_or_null,
      "igst_rate": number_or_null,
      "igst_amount": number_or_null,
      "total": number_or_null
    }
  ],
  "subtotal": number_or_null,
  "total_cgst": number_or_null,
  "total_sgst": number_or_null,
  "total_igst": number_or_null,
  "total_tax": number_or_null,
  "grand_total": number_or_null,
  "currency": "INR",
  "payment_mode": "string or null",
  "invoice_type": "Tax Invoice / Bill of Supply / Proforma / Unknown",
  "is_gst_invoice": true_or_false,
  "notes": "string or null"
}"""

def strip_markdown(text: str) -> str:
    # Remove markdown formatting like ```json and ```
    text = re.sub(r"^```json\s*", "", text.strip(), flags=re.IGNORECASE)
    text = re.sub(r"```$", "", text.strip())
    return text.strip()

def extract_structured_data(raw_ocr_text: str) -> dict:
    if not raw_ocr_text.strip():
        return {"extraction_status": "failed", "error": "Empty OCR text"}

    client = OpenAI(
        api_key=os.getenv("XAI_API_KEY"),
        base_url="https://api.x.ai/v1"
    )

    messages = [
        {"role": "system", "content": "You are an expert Indian invoice parser. Return ONLY valid JSON, no markdown, no explanation, no backticks."},
        {"role": "user", "content": f"Extract structured data from this invoice text:\n\n{raw_ocr_text}\n\nReturn this exact JSON schema:\n{JSON_SCHEMA_STRING}\n\nRules:\n- All monetary values must be numbers (float), not strings\n- Dates must be in YYYY-MM-DD format\n- If a field is not present, return null — never guess\n- GSTIN format: 15 characters\n- PAN format: 10 characters\n- Return ONLY the JSON object"}
    ]

    def try_extraction(msg):
        response = client.chat.completions.create(
            model="grok-4.3",
            messages=msg,
            max_tokens=3000
        )
        return response.choices[0].message.content

    try:
        result_text = try_extraction(messages)
        return json.loads(strip_markdown(result_text))
    except Exception as e:
        logger.error(f"First extraction attempt failed: {e}. Retrying with simpler prompt...")
        try:
            # Simpler prompt
            messages[0]["content"] = "You are a JSON converter. Convert the invoice text to JSON."
            result_text = try_extraction(messages)
            return json.loads(strip_markdown(result_text))
        except Exception as retry_e:
            logger.error(f"Retry extraction failed: {retry_e}")
            return {"extraction_status": "partial", "error": str(retry_e)}
