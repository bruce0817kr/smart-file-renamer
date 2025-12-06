import logging
import fitz  # PyMuPDF
from pathlib import Path
from typing import Optional
from src.core.gemini_client import GeminiClient

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """
    Handles the processing of documents: extracting text and generating names.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.gemini_client = GeminiClient(api_key)

    def process_file(self, file_path: str) -> Optional[str]:
        """
        Process a file: extract text -> call AI -> return new name.
        Fallbacks to Vision Mode (OCR) if text is empty.
        """
        path = Path(file_path)
        if not path.exists():
            logger.error(f"File not found: {file_path}")
            return None

        try:
            text = ""
            image = None
            
            if path.suffix.lower() == '.pdf':
                text = self._extract_text_from_pdf(path)
                # If text is very short/empty, try Vision Mode
                if len(text.strip()) < 50:
                    logger.info(f"Low text content ({len(text)} chars). Switching to Vision Mode for {path.name}")
                    image = self._extract_image_from_pdf(path)
            else:
                # TODO: Handle direct images (jpg, png)
                logger.warning(f"Unsupported file type for text mode: {path.suffix}")
                return None

            new_name = None
            if image:
                new_name = self.gemini_client.generate_filename_from_image(image)
            elif text:
                new_name = self.gemini_client.generate_filename(text)
            else:
                 logger.warning(f"No text and no image extracted from {file_path}")

            if new_name:
                 # Append original extension
                return f"{new_name}{path.suffix}"
            
            return None

        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            return None

    def _extract_text_from_pdf(self, path: Path) -> str:
        """Extracts text from the first few pages of a PDF."""
        text = ""
        try:
            with fitz.open(path) as doc:
                # Read specific number of pages to save time/tokens
                for page_num in range(min(3, len(doc))): 
                    page = doc[page_num]
                    text += page.get_text() + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"PyMuPDF error: {e}")
            return ""

    def _extract_image_from_pdf(self, path: Path):
        """Render the first page of PDF as an image for Vision AI."""
        try:
            import io
            from PIL import Image
            
            with fitz.open(path) as doc:
                if len(doc) < 1: 
                    return None
                page = doc[0]
                pix = page.get_pixmap(dpi=150) # 150 DPI is enough for OCR
                img_data = pix.tobytes("png")
                return Image.open(io.BytesIO(img_data))
        except Exception as e:
            logger.error(f"Failed to extract image from PDF: {e}")
            return None
