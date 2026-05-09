import json
import os
import time
import hashlib
from typing import List
from pydantic import ValidationError
import httpx
from app.core.config import settings
from app.services.extraction.schemas import ForensicExtractionResult, ExtractedEntity

class ExtractionService:
    def __init__(self):
        self.api_key = settings.FEATHERLESS_API_KEY
        self.base_url = settings.FEATHERLESS_BASE_URL
        self.model = "meta-llama/Meta-Llama-3-8B-Instruct" 
        
    def _get_cache_key(self, ocr_hash: str, version: str) -> str:
        key_str = f"{ocr_hash}_{self.model}_{version}"
        return hashlib.md5(key_str.encode()).hexdigest()

    def _read_cache(self, cache_key: str):
        if not os.path.exists(settings.CACHE_DIR):
            return None
        cache_path = os.path.join(settings.CACHE_DIR, f"extraction_{cache_key}.json")
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def _write_cache(self, cache_key: str, data: dict):
        if not os.path.exists(settings.CACHE_DIR):
            os.makedirs(settings.CACHE_DIR)
        cache_path = os.path.join(settings.CACHE_DIR, f"extraction_{cache_key}.json")
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def extract_entities(self, raw_text: str, evidence_id: str, ocr_confidence: float) -> dict:
        start_time = time.time()
        version = "v1.0"
        
        ocr_hash = hashlib.md5(raw_text.encode('utf-8')).hexdigest()
        cache_key = self._get_cache_key(ocr_hash, version)
        
        cached_result = self._read_cache(cache_key)
        if cached_result:
            return cached_result
            
        system_prompt = '''You are a forensic intelligence extraction system.
Extract all entities from the text exactly matching this JSON schema:
{
  "entities": [
    {
      "entity_type": "injury|timestamp|location|weapon|witness_reference|environmental_observation|device_identifier|metadata_entity|medical_finding|gps_indicator",
      "value": "extracted text",
      "confidence": 0.95,
      "source_page": 1
    }
  ]
}
Output ONLY valid JSON. No markdown, no explanations.'''

        user_prompt = f"Extract entities from this evidence:\n\n{raw_text[:4000]}"
        
        try:
            if not self.api_key or self.api_key == "dummy_key_for_now":
                mock_json = {
                    "entities": [
                        {"entity_type": "location", "value": "Extracted Location (Mocked)", "confidence": 0.8, "source_page": 1},
                        {"entity_type": "timestamp", "value": "2023-10-25 14:30:00", "confidence": 0.9, "source_page": 1}
                    ]
                }
                raw_response = json.dumps(mock_json)
            else:
                response = httpx.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        "temperature": 0.1,
                        "response_format": {"type": "json_object"}
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                raw_response = response.json()["choices"][0]["message"]["content"]
            
            # JSON repair
            if raw_response.startswith("```json"):
                raw_response = raw_response.replace("```json", "").replace("```", "").strip()
            
            parsed = json.loads(raw_response)
            validated = ForensicExtractionResult(**parsed)
            
            entities_list = []
            for ent in validated.entities:
                # Hybrid confidence: LLM self-confidence * OCR confidence
                hybrid_conf = ent.confidence * ocr_confidence
                
                entities_list.append({
                    "entity_type": ent.entity_type,
                    "value": ent.value,
                    "confidence": round(hybrid_conf, 2),
                    "source_model": self.model,
                    "source_page": ent.source_page,
                    "source_evidence_id": evidence_id
                })
                
            result = {
                "status": "success",
                "version": version,
                "duration_ms": int((time.time() - start_time) * 1000),
                "entities": entities_list,
                "cache_key": cache_key
            }
            
        except Exception as e:
            result = {
                "status": "failed",
                "error": str(e),
                "version": version,
                "duration_ms": int((time.time() - start_time) * 1000),
                "entities": [],
                "cache_key": cache_key
            }
            
        self._write_cache(cache_key, result)
        return result
