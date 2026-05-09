import csv
import json
import fitz

class EvidenceParser:
    def parse(self, filepath: str, file_type: str) -> str:
        if file_type == "txt":
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        elif file_type == "csv":
            rows = []
            with open(filepath, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    rows.append(dict(row))
            return json.dumps(rows, indent=2)
        elif file_type == "json":
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        elif file_type == "pdf":
            doc = fitz.open(filepath)
            full_text = ""
            for page in doc:
                text = page.get_text("text")
                if text:
                    full_text += text + "\n"
            return full_text.strip()
        return ""
