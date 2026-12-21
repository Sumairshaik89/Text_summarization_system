"""PDF document text extractor using PyMuPDF (fitz) with scanned OCR fallback."""

from typing import Dict, Any, Union
from pathlib import Path
from backend.app.input_handlers.base import BaseInputHandler
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.preprocessing.cleaner import clean_text
from backend.app.core.logging import logger


class PDFHandler(BaseInputHandler):
    """Extracts text from PDF documents with scanned page detection and OCR fallback."""

    def extract_text(
        self, source: Union[str, Path, bytes], ocr_fallback: bool = True, **kwargs
    ) -> Dict[str, Any]:
        """
        Extracts text from PDF file path or raw bytes.
        """
        doc = None
        extracted_pages = []
        is_scanned = False
        total_pages = 0
        metadata = {}

        try:
            import fitz  # PyMuPDF

            if isinstance(source, (str, Path)):
                doc = fitz.open(str(source))
            else:
                doc = fitz.open(stream=source, filetype="pdf")

            if doc.is_encrypted:
                return {
                    "text": "",
                    "word_count": 0,
                    "sentence_count": 0,
                    "metadata": {"is_encrypted": True},
                    "success": False,
                    "error_message": "The PDF document is password-protected or encrypted.",
                }

            total_pages = len(doc)
            metadata = {
                "title": doc.metadata.get("title", ""),
                "author": doc.metadata.get("author", ""),
                "page_count": total_pages,
            }

            for page_num in range(total_pages):
                page = doc.load_page(page_num)
                page_text = page.get_text("text")
                if page_text and page_text.strip():
                    extracted_pages.append(page_text.strip())

            combined_text = "\n\n".join(extracted_pages).strip()

            # Check if document appears to be scanned (zero or minimal text across pages)
            if (not combined_text or len(combined_text.split()) < 15) and total_pages > 0:
                is_scanned = True
                logger.info("PDF has negligible text; attempting OCR fallback on page images...")
                if ocr_fallback:
                    ocr_pages = []
                    try:
                        from PIL import Image
                        import io
                        import pytesseract

                        for page_num in range(min(total_pages, 10)):  # OCR first 10 pages max for responsiveness
                            page = doc.load_page(page_num)
                            pix = page.get_pixmap(dpi=150)
                            img = Image.open(io.BytesIO(pix.tobytes()))
                            ocr_text = pytesseract.image_to_string(img)
                            if ocr_text and ocr_text.strip():
                                ocr_pages.append(ocr_text.strip())
                        if ocr_pages:
                            combined_text = "\n\n".join(ocr_pages)
                            metadata["ocr_applied"] = True
                    except Exception as ocr_err:
                        logger.warning(f"OCR fallback on scanned PDF failed: {ocr_err}")
                        metadata["ocr_error"] = str(ocr_err)

        except ImportError:
            # Fallback to pypdf if fitz is not yet imported
            try:
                import pypdf
                import io

                if isinstance(source, (str, Path)):
                    reader = pypdf.PdfReader(str(source))
                else:
                    reader = pypdf.PdfReader(io.BytesIO(source))

                total_pages = len(reader.pages)
                for p in reader.pages:
                    txt = p.extract_text()
                    if txt:
                        extracted_pages.append(txt)
                combined_text = "\n\n".join(extracted_pages).strip()
                metadata = {"page_count": total_pages}
            except Exception as e:
                return {
                    "text": "",
                    "word_count": 0,
                    "sentence_count": 0,
                    "metadata": {},
                    "success": False,
                    "error_message": f"Failed to parse PDF document: {str(e)}",
                }
        except Exception as e:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": f"Could not read PDF: {str(e)}",
            }
        finally:
            if doc:
                try:
                    doc.close()
                except Exception:
                    pass

        cleaned = clean_text(combined_text)
        words = cleaned.split()
        sentences = segment_sentences(cleaned)

        if not cleaned:
            msg = (
                "No extractable text was found in this PDF. "
                "It may be a scanned image-only PDF. Please try uploading as an Image or configure Tesseract OCR."
            )
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": metadata,
                "success": False,
                "error_message": msg,
            }

        metadata.update({
            "is_scanned": is_scanned,
            "char_count": len(cleaned),
        })

        return {
            "text": cleaned,
            "word_count": len(words),
            "sentence_count": len(sentences),
            "metadata": metadata,
            "success": True,
            "error_message": None,
        }
