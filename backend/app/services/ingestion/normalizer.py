import os
from datetime import datetime

class EvidenceNormalizer:
    def classify_evidence(self, filename: str, content: str = "") -> str:
        """Auto-classify evidence type from filename and content keywords."""
        name_lower = filename.lower()
        if any(k in name_lower for k in ["autopsy", "postmortem", "medical"]):
            return "autopsy_report"
        if any(k in name_lower for k in ["witness", "statement", "testimony"]):
            return "witness_statement"
        if any(k in name_lower for k in ["gps", "location", "geo"]):
            return "gps_log"
        if any(k in name_lower for k in ["mobile", "phone", "cell", "metadata"]):
            return "mobile_metadata"
        if any(k in name_lower for k in ["cctv", "camera", "footage", "log"]):
            return "cctv_log"
        if any(k in name_lower for k in ["elevator", "access", "entry"]):
            return "access_log"
        return "general_document"
    
    def extract_metadata(self, filepath: str) -> dict:
        stat = os.stat(filepath)
        return {
            "file_size_bytes": stat.st_size,
            "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        }
