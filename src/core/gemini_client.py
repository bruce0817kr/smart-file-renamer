import os
import logging
import google.generativeai as genai
from typing import Optional

logger = logging.getLogger(__name__)

class GeminiClient:
    """Client for interacting with Google Gemini 2.0 Flash API."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found. AI features will be disabled.")
            self.model = None
            return

        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp') # Using experimental/latest flash model
            logger.info("GeminiClient initialized with model: gemini-2.0-flash-exp")
        except Exception as e:
            logger.error(f"Failed to initialize GeminiClient: {e}")
            self.model = None

    def generate_filename(self, text_content: str) -> Optional[str]:
        """
        Generates a filename based on the provided text content.
        
        Args:
            text_content: The text extracted from the document.
            
        Returns:
            str: The suggested filename (e.g., "2024-05-12_Invoice_Samsung.pdf") or None on failure.
        """
        if not self.model:
            logger.error("Gemini model not initialized.")
            return None

        prompt = f"""
        You are a professional file archiver.
        Analyze the following document text and generate a concise, standardized filename.
        
        Rules:
        1. Format: YYYY-MM-DD_Type_Subject.extension (ignore extension for now, just the name).
        2. Identify the document date (use today if not found).
        3. Identify the document type (e.g., Invoice, Contract, Receipt, Report).
        4. Identify the subject/sender/company.
        5. Output ONLY the filename string. No markdown, no explanations.
        6. Replace spaces with underscores.
        
        Document Text:
        {text_content[:2000]}  # Truncate to avoid context limit issues for now
        """

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,  # Low temperature for deterministic output
                    max_output_tokens=50
                )
            )
            
            filename = response.text.strip()
            # Basic sanitization
            filename = filename.replace(" ", "_").replace("/", "-").replace(":", "")
            logger.info(f"Generated filename: {filename}")
            return filename

        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return None

    def generate_filename_from_image(self, image_data) -> Optional[str]:
        """
        Generates a filename based on the provided image (Vision Mode).
        
        Args:
            image_data: PIL Image object.
            
        Returns:
            str: Suggested filename.
        """
        if not self.model:
            return None

        prompt = """
        You are a professional file archiver.
        Look at this document image and generate a concise, standardized filename.
        
        Rules:
        1. Format: YYYY-MM-DD_Type_Subject.extension (ignore extension)
        2. Identify date, type (Invoice, Receipt, etc), and sender/subject.
        3. Output ONLY the filename string.
        4. Replace spaces with underscores.
        """

        try:
            response = self.model.generate_content(
                [prompt, image_data],
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=50
                )
            )
            filename = response.text.strip()
            filename = filename.replace(" ", "_").replace("/", "-").replace(":", "")
            logger.info(f"Generated filename (Vision): {filename}")
            return filename
        except Exception as e:
            logger.error(f"Gemini Vision API error: {e}")
            return None
