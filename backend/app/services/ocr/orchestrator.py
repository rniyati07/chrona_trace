import fitz
import os
import time
import json
import hashlib
from app.core.config import settings

class OCRService:
    _instance = None
    _paddle_ocr = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(OCRService, cls).__new__(cls)
        return cls._instance

    def _get_paddle(self):
        if self._paddle_ocr is None:
            from paddleocr import PaddleOCR
            # Initialize singleton
            self._paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
        return self._paddle_ocr

    def _get_cache_key(self, filepath: str) -> str:
        stat = os.stat(filepath)
        key_str = f"{filepath}_{stat.st_size}_{stat.st_mtime}"
        return hashlib.md5(key_str.encode()).hexdigest()

    def _read_cache(self, cache_key: str):
        if not os.path.exists(settings.CACHE_DIR):
            return None
        cache_path = os.path.join(settings.CACHE_DIR, f"{cache_key}.json")
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def _write_cache(self, cache_key: str, data: dict):
        if not os.path.exists(settings.CACHE_DIR):
            os.makedirs(settings.CACHE_DIR)
        cache_path = os.path.join(settings.CACHE_DIR, f"{cache_key}.json")
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def extract_text(self, filepath: str, file_type: str) -> dict:
        start_time = time.time()
        
        cache_key = self._get_cache_key(filepath)
        cached_result = self._read_cache(cache_key)
        if cached_result:
            return cached_result
            
        result = {
            "raw_text": "",
            "ocr_confidence": 0.0,
            "ocr_source": "none",
            "document_type": file_type,
            "pages_processed": 0,
            "ocr_status": "failed",
            "fallback_reason": "",
            "duration_ms": 0
        }

        try:
            if file_type == "pdf":
                doc = fitz.open(filepath)
                result["pages_processed"] = len(doc)
                
                # PyMuPDF Native
                full_text = ""
                for page in doc:
                    text = page.get_text("text")
                    if text:
                        full_text += text + "\n"
                
                full_text = full_text.strip()
                density = len(full_text) / max(1, len(doc))
                
                if density > 100: 
                    result["raw_text"] = full_text
                    result["ocr_source"] = "pymupdf_native"
                    result["ocr_confidence"] = 1.0
                    result["ocr_status"] = "success"
                else:
                    # PaddleOCR Fallback
                    result["fallback_reason"] = "low_text_density" if full_text else "empty_extraction"
                    ocr = self._get_paddle()
                    ocr_text = ""
                    total_conf = 0.0
                    conf_count = 0
                    
                    import numpy as np
                    import cv2
                    
                    for page in doc:
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                        img_bytes = pix.tobytes("png")
                        nparr = np.frombuffer(img_bytes, np.uint8)
                        img_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                        
                        res = ocr.ocr(img_np, cls=True)
                        if res and res[0]:
                            for line in res[0]:
                                ocr_text += line[1][0] + "\n"
                                total_conf += line[1][1]
                                conf_count += 1
                                
                    result["raw_text"] = ocr_text.strip()
                    result["ocr_source"] = "paddleocr_fallback"
                    result["ocr_confidence"] = (total_conf / conf_count) if conf_count > 0 else 0.0
                    result["ocr_status"] = "success"

            elif file_type in ["png", "jpg", "jpeg"]:
                result["pages_processed"] = 1
                ocr = self._get_paddle()
                res = ocr.ocr(filepath, cls=True)
                ocr_text = ""
                total_conf = 0.0
                conf_count = 0
                if res and res[0]:
                    for line in res[0]:
                        ocr_text += line[1][0] + "\n"
                        total_conf += line[1][1]
                        conf_count += 1
                
                result["raw_text"] = ocr_text.strip()
                result["ocr_source"] = "paddleocr_native"
                result["ocr_confidence"] = (total_conf / conf_count) if conf_count > 0 else 0.0
                result["ocr_status"] = "success"
            
            else:
                from app.services.ingestion.parser import EvidenceParser
                parser = EvidenceParser()
                text = parser.parse(filepath, file_type)
                result["raw_text"] = text
                result["ocr_source"] = "standard_parser"
                result["ocr_confidence"] = 1.0
                result["ocr_status"] = "success"
                result["pages_processed"] = 1
                
        except Exception as e:
            result["ocr_status"] = "failed"
            result["fallback_reason"] = str(e)
            
        result["duration_ms"] = int((time.time() - start_time) * 1000)
        self._write_cache(cache_key, result)
        
        return result
