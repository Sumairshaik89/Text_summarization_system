"""Image, Newspaper, and Magazine OCR text extractor using Pillow, OpenCV, and pytesseract."""

import os
import shutil
from typing import Dict, Any, Union, Optional, Tuple
from pathlib import Path
import io
import numpy as np
from PIL import Image

from backend.app.input_handlers.base import BaseInputHandler
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.preprocessing.cleaner import clean_text
from backend.app.core.config import settings
from backend.app.core.logging import logger


def find_tesseract_executable() -> Optional[str]:
    """Finds Tesseract binary in PATH or standard installation paths."""
    if settings.TESSERACT_CMD and os.path.exists(settings.TESSERACT_CMD):
        return settings.TESSERACT_CMD

    which_tess = shutil.which("tesseract")
    if which_tess:
        return which_tess

    # Standard Windows paths
    candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


class ImageHandler(BaseInputHandler):
    """
    Extracts text from images, newspaper clips, and magazine scans using
    computer vision preprocessing and OCR.
    """

    def __init__(self):
        self.tesseract_cmd = find_tesseract_executable()

    def preprocess_image(
        self, pil_image: Image.Image, mode: str = "standard"
    ) -> Tuple[Image.Image, Dict[str, Any]]:
        """
        Preprocesses image with OpenCV to enhance OCR readability.
        
        Modes:
        - standard: Grayscale + contrast enhancement
        - threshold: Otsu adaptive binarization (great for newspapers)
        - denoise: Median blur noise reduction + adaptive threshold
        """
        metadata: Dict[str, Any] = {"preprocessing_mode": mode}
        try:
            import cv2

            # Convert PIL to CV2 BGR
            cv_img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

            # 1. Grayscale
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

            if mode == "threshold" or mode == "newspaper":
                # Otsu binarization
                blur = cv2.GaussianBlur(gray, (3, 3), 0)
                _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                processed = thresh
                metadata["thresholding"] = "Otsu"
            elif mode == "denoise":
                # Denoise with median blur
                denoised = cv2.medianBlur(gray, 3)
                thresh = cv2.adaptiveThreshold(
                    denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
                )
                processed = thresh
                metadata["denoised"] = True
            else:
                # Standard: Grayscale + slight contrast normalization
                processed = cv2.normalize(gray, None, alpha=0, beta=255, norm_type=cv2.NORM_MINMAX)

            # Convert back to PIL Image
            result_img = Image.fromarray(processed)
            return result_img, metadata

        except Exception as e:
            logger.warning(f"OpenCV image preprocessing skipped ({e}), using PIL grayscale.")
            return pil_image.convert("L"), {"preprocessing": "PIL Grayscale"}

    def extract_text(
        self,
        source: Union[str, Path, bytes, Image.Image],
        preprocess_mode: str = "standard",
        lang: str = "eng",
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Performs OCR on an image and extracts text.
        """
        # Load image
        try:
            if isinstance(source, Image.Image):
                img = source
            elif isinstance(source, (str, Path)):
                img = Image.open(str(source))
            else:
                img = Image.open(io.BytesIO(source))
        except Exception as e:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": f"Could not decode image file: {str(e)}",
            }

        img_width, img_height = img.size

        # Preprocess
        processed_img, prep_meta = self.preprocess_image(img, mode=preprocess_mode)

        # Configure Tesseract path
        try:
            import pytesseract

            tess_path = self.tesseract_cmd or find_tesseract_executable()
            if tess_path:
                pytesseract.pytesseract.tesseract_cmd = tess_path

            # Run OCR with confidence extraction
            ocr_data = pytesseract.image_to_data(
                processed_img, lang=lang, output_type=pytesseract.Output.DICT
            )

            # Extract words and confidences
            valid_words = []
            confidences = []
            for i, word in enumerate(ocr_data["text"]):
                conf = int(ocr_data["conf"][i])
                if word.strip() and conf > 0:
                    valid_words.append(word.strip())
                    confidences.append(conf)

            raw_text = " ".join(valid_words)
            avg_conf = round(float(np.mean(confidences)), 2) if confidences else 0.0

            if not raw_text.strip():
                # Direct string extraction fallback
                raw_text = pytesseract.image_to_string(processed_img, lang=lang)

        except Exception as e:
            err_msg = str(e)
            if "tesseract is not installed" in err_msg.lower() or "not recognized" in err_msg.lower():
                return {
                    "text": "",
                    "word_count": 0,
                    "sentence_count": 0,
                    "metadata": {"tesseract_missing": True},
                    "success": False,
                    "error_message": (
                        "Tesseract OCR is not installed or not found in system PATH. "
                        "Please install Tesseract OCR from https://github.com/UB-Mannheim/tesseract/wiki "
                        "or set TESSERACT_CMD in the configuration."
                    ),
                }
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": f"OCR processing failed: {err_msg}",
            }

        cleaned = clean_text(raw_text)
        words = cleaned.split()
        sentences = segment_sentences(cleaned)

        if not cleaned:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {"width": img_width, "height": img_height},
                "success": False,
                "error_message": "No readable text could be recognized from the image.",
            }

        metadata = {
            "image_width": img_width,
            "image_height": img_height,
            "ocr_confidence_percent": avg_conf,
            "preprocessing": prep_meta,
            "char_count": len(cleaned),
        }

        return {
            "text": cleaned,
            "word_count": len(words),
            "sentence_count": len(sentences),
            "metadata": metadata,
            "success": True,
            "error_message": None,
        }
