import os
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

def extract_raw_text_from_images(pages_base64: list[str]) -> str:
    """
    Send base64 PDF pages to Grok Vision to extract raw text.
    """
    client = OpenAI(
        api_key=os.getenv("XAI_API_KEY"),
        base_url="https://api.x.ai/v1"
    )

    content = []
    for page_b64 in pages_base64:
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{page_b64}"}
        })
    content.append({
        "type": "text",
        "text": "This is a multi-page invoice PDF. Extract ALL text exactly as it appears on every page, including numbers, dates, GSTIN, PAN, tax breakdowns, addresses, totals, and line items. Do not summarize. Return raw extracted text only."
    })

    try:
        response = client.chat.completions.create(
            model="grok-4.3",
            messages=[{"role": "user", "content": content}],
            max_tokens=4000
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Grok OCR failed: {e}. Retrying...")
        try:
            response = client.chat.completions.create(
                model="grok-4.3",
                messages=[{"role": "user", "content": content}],
                max_tokens=4000
            )
            return response.choices[0].message.content
        except Exception as retry_e:
            logger.error(f"Grok OCR retry failed: {retry_e}")
            raise retry_e
