import fitz
import base64
import io
import logging

logger = logging.getLogger(__name__)

def pdf_to_base64_images(pdf_bytes: bytes) -> list[str]:
    """
    Convert a PDF into a list of base64 encoded PNG images (one per page).
    Uses PyMuPDF (fitz) to render pages at 300 DPI.
    """
    pages_base64 = []
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            # 300 DPI is approximately a zoom factor of 4.16 if default is 72, but we can set dpi directly in recent versions
            # Or use a matrix: zoom = 300/72 = 4.1666
            zoom = 300 / 72
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PNG
            png_bytes = pix.tobytes("png")
            
            # Base64 encode
            b64 = base64.b64encode(png_bytes).decode("utf-8")
            pages_base64.append(b64)
            
        doc.close()
    except Exception as e:
        logger.error(f"Error converting PDF to images: {e}")
        raise e
        
    return pages_base64
