"""Microsoft Word (.docx) document text extractor."""

from typing import Dict, Any, Union
from pathlib import Path
import io
from backend.app.input_handlers.base import BaseInputHandler
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.preprocessing.cleaner import clean_text


class DocxHandler(BaseInputHandler):
    """Extracts text from Microsoft Word (.docx) documents."""

    def extract_text(self, source: Union[str, Path, bytes], **kwargs) -> Dict[str, Any]:
        """
        Extracts paragraphs and tables from a .docx file or bytes.
        """
        try:
            import docx

            if isinstance(source, (str, Path)):
                doc = docx.Document(str(source))
            else:
                doc = docx.Document(io.BytesIO(source))

            extracted_elements = []

            # 1. Paragraphs (including headings)
            for p in doc.paragraphs:
                text = p.text.strip()
                if text:
                    extracted_elements.append(text)

            # 2. Tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        extracted_elements.append(row_text)

            combined_text = "\n\n".join(extracted_elements)
            cleaned = clean_text(combined_text)
            words = cleaned.split()
            sentences = segment_sentences(cleaned)

            if not cleaned:
                return {
                    "text": "",
                    "word_count": 0,
                    "sentence_count": 0,
                    "metadata": {},
                    "success": False,
                    "error_message": "The Word document contains no readable text.",
                }

            return {
                "text": cleaned,
                "word_count": len(words),
                "sentence_count": len(sentences),
                "metadata": {
                    "paragraph_count": len(doc.paragraphs),
                    "table_count": len(doc.tables),
                    "char_count": len(cleaned),
                },
                "success": True,
                "error_message": None,
            }

        except Exception as e:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": f"Failed to extract text from Word document: {str(e)}",
            }
