# 🧠 CHRONATRACE — ELITE ENGINEERING EXECUTION ROADMAP
## AI-Powered Forensic Timeline & Evidence Intelligence Assistant
### Modular Multi-LLM Forensic Intelligence Operating System

---

> **Document Type:** Engineering Execution Roadmap
> **Audience:** Technical Team, AI Engineers, Full-Stack Developers
> **Architecture:** Modular Multi-LLM Forensic Intelligence System
> **Mode:** MVP-First → Incremental Hardening → Demo-Polished

---

# PHASE 1 — PROJECT FOUNDATION

> **Goal:** Establish a production-grade monorepo, initialize all services, configure all API integrations, and create the foundational folder architecture before writing a single line of feature code.

---

## 1A — Repository & Monorepo Structure

### Objective
Set up a clean, scalable monorepo so every team member operates in the same structure. A bad repo structure will cause merge conflicts, import errors, and confusion during the hackathon crunch.

### Tasks
1. Initialize a Git repository: `git init chronatrace`
2. Create the monorepo folder structure:

```
chronatrace/
├── backend/
│   ├── app/
│   │   ├── api/             # FastAPI route files
│   │   ├── core/            # Config, security, settings
│   │   ├── models/          # SQLite ORM models
│   │   ├── services/        # Business logic modules
│   │   │   ├── ocr/
│   │   │   ├── extraction/
│   │   │   ├── timeline/
│   │   │   ├── contradiction/
│   │   │   ├── rag/
│   │   │   ├── cctv/
│   │   │   ├── reasoning/
│   │   │   └── chatbot/
│   │   ├── utils/
│   │   └── main.py
│   ├── data/
│   │   ├── uploads/
│   │   ├── cache/
│   │   └── chroma_db/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── (pages)/
│   │   ├── components/
│   │   │   ├── dashboard/
│   │   │   ├── timeline/
│   │   │   ├── graph/
│   │   │   ├── chatbot/
│   │   │   └── evidence/
│   │   ├── hooks/
│   │   ├── lib/
│   │   └── store/
│   ├── public/
│   ├── tailwind.config.ts
│   └── next.config.ts
├── docs/
│   ├── architecture.md
│   └── api_reference.md
├── .gitignore
└── README.md
```

3. Initialize `.gitignore` — exclude: `.env`, `__pycache__`, `node_modules`, `chroma_db/`, `uploads/`, `*.db`
4. Create a root-level `Makefile` with shortcuts:

```makefile
dev-backend:
    cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend:
    cd frontend && npm run dev

install-all:
    cd backend && pip install -r requirements.txt
    cd frontend && npm install
```

### Tools & Libraries
- Git, GitHub/GitLab
- Make (or just document scripts)

### Inputs & Outputs
- **Input:** Nothing
- **Output:** Clean monorepo with all folders initialized

### Engineering Notes
- Create empty `__init__.py` files in all Python packages immediately. Missing these causes silent import failures.
- Use `backend/app/core/config.py` as the single source of truth for all config — never hardcode strings anywhere else.

### Common Mistakes
- Putting all FastAPI routes in `main.py` — route files must be split by domain from day one
- Skipping the `services/` layer and writing logic directly in routes (kills testability)
- Mixing frontend and backend configs in the same `.env`

### Deliverables
- Initialized Git repository
- Full folder structure
- Makefile or shell scripts for dev startup

---

## 1B — Backend Initialization (FastAPI + SQLite)

### Objective
Stand up a production-structured FastAPI application with SQLite database, basic health check, CORS setup, and environment configuration.

### Tasks

1. Create `requirements.txt`:

```
fastapi==0.111.0
uvicorn[standard]==0.30.1
python-multipart==0.0.9
sqlalchemy==2.0.31
aiosqlite==0.20.0
python-dotenv==1.0.1
httpx==0.27.0
pydantic-settings==2.3.4
paddleocr==2.7.3
PyMuPDF==1.24.5
chromadb==0.5.3
sentence-transformers==3.0.1
pandas==2.2.2
networkx==3.3
ultralytics==8.2.48
opencv-python-headless==4.10.0.84
numpy==1.26.4
```

2. Create `backend/app/core/config.py`:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "CHRONATRACE"
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/chronatrace.db"
    FEATHERLESS_API_KEY: str
    FEATHERLESS_BASE_URL: str = "https://api.featherless.ai/v1"
    CHROMA_PERSIST_PATH: str = "./data/chroma_db"
    UPLOAD_DIR: str = "./data/uploads"
    CACHE_DIR: str = "./data/cache"
    SECRET_KEY: str = "changeme"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

3. Create `backend/app/main.py`:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import evidence, timeline, contradiction, rag, reasoning, chatbot
from app.core.config import settings

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(evidence.router, prefix="/api/evidence", tags=["evidence"])
app.include_router(timeline.router, prefix="/api/timeline", tags=["timeline"])
app.include_router(contradiction.router, prefix="/api/contradiction", tags=["contradiction"])
app.include_router(rag.router, prefix="/api/rag", tags=["rag"])
app.include_router(reasoning.router, prefix="/api/reasoning", tags=["reasoning"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["chatbot"])

@app.get("/health")
async def health():
    return {"status": "ok", "system": settings.APP_NAME}
```

4. Create SQLite models in `backend/app/models/`:

```python
# models/evidence.py
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
import datetime

Base = declarative_base()

class Evidence(Base):
    __tablename__ = "evidence"
    id = Column(Integer, primary_key=True)
    filename = Column(String)
    evidence_type = Column(String)   # autopsy, witness, cctv, gps, mobile
    raw_text = Column(Text)
    parsed_entities = Column(JSON)
    upload_time = Column(DateTime, default=datetime.datetime.utcnow)

class TimelineEvent(Base):
    __tablename__ = "timeline_events"
    id = Column(Integer, primary_key=True)
    evidence_id = Column(Integer)
    timestamp = Column(DateTime)
    event_description = Column(Text)
    source = Column(String)
    confidence = Column(Float)

class Contradiction(Base):
    __tablename__ = "contradictions"
    id = Column(Integer, primary_key=True)
    contradiction_type = Column(String)
    description = Column(Text)
    evidence_ids = Column(JSON)
    severity = Column(String)   # low, medium, high, critical

class CachedOutput(Base):
    __tablename__ = "cached_outputs"
    id = Column(Integer, primary_key=True)
    cache_key = Column(String, unique=True, index=True)
    output = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
```

5. Create a DB initialization script: `backend/app/core/database.py`

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.evidence import Base

engine = create_async_engine(settings.DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

### Tools & Libraries
- FastAPI, SQLAlchemy (async), aiosqlite, Pydantic

### Inputs & Outputs
- **Input:** `.env` file with API keys
- **Output:** Running FastAPI server at `localhost:8000`, `/health` returns 200

### Common Mistakes
- Using synchronous SQLAlchemy with async FastAPI — always use `aiosqlite` + `AsyncSession`
- Forgetting CORS setup — frontend calls will fail silently
- Storing upload files in the repo instead of `/data/uploads/`

### Deliverables
- `requirements.txt`
- `main.py` with all routers registered
- SQLite models created and DB initialized
- `/health` endpoint verified working

---

## 1C — Frontend Initialization (Next.js + Tailwind)

### Objective
Initialize a production-grade Next.js frontend with Tailwind CSS, global state management, and API client configuration.

### Tasks

1. Bootstrap Next.js:
```bash
npx create-next-app@latest frontend \
  --typescript --tailwind --app --src-dir=false --import-alias="@/*"
```

2. Install additional libraries:
```bash
cd frontend
npm install reactflow recharts framer-motion zustand axios
npm install @radix-ui/react-dialog @radix-ui/react-tabs lucide-react
npm install clsx tailwind-merge
```

3. Create `frontend/lib/api.ts` — centralized API client:
```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api',
  timeout: 60000,
});

export default api;
```

4. Create Zustand global store at `frontend/store/investigation.ts`:
```typescript
import { create } from 'zustand';

interface InvestigationStore {
  evidenceList: Evidence[];
  timelineEvents: TimelineEvent[];
  contradictions: Contradiction[];
  scenarios: Scenario[];
  activeEvidenceId: number | null;
  setEvidenceList: (list: Evidence[]) => void;
  setTimelineEvents: (events: TimelineEvent[]) => void;
  setContradictions: (c: Contradiction[]) => void;
  setScenarios: (s: Scenario[]) => void;
}

export const useInvestigationStore = create<InvestigationStore>((set) => ({
  evidenceList: [],
  timelineEvents: [],
  contradictions: [],
  scenarios: [],
  activeEvidenceId: null,
  setEvidenceList: (list) => set({ evidenceList: list }),
  setTimelineEvents: (events) => set({ timelineEvents: events }),
  setContradictions: (c) => set({ contradictions: c }),
  setScenarios: (s) => set({ scenarios: s }),
}));
```

5. Configure `tailwind.config.ts` with forensic dark theme:
```typescript
import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        forensic: {
          bg: '#0A0D14',
          surface: '#111827',
          border: '#1F2937',
          accent: '#F59E0B',
          alert: '#EF4444',
          safe: '#10B981',
          muted: '#6B7280',
        }
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'monospace'],
        display: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
export default config
```

### Tools & Libraries
- Next.js 14+, Tailwind CSS, Zustand, Axios, Framer Motion, React Flow, Recharts

### Common Mistakes
- Using `useEffect` for data fetching instead of React Query / SWR — causes race conditions
- Not configuring global NEXT_PUBLIC_API_URL from `.env.local`
- Installing react-flow without the CSS import (causes invisible nodes)

### Deliverables
- Next.js app running on `localhost:3000`
- Global Zustand store
- API client configured
- Tailwind forensic theme applied

---

# PHASE 2 — EVIDENCE INGESTION SYSTEM

> **Goal:** Build a robust evidence ingestion pipeline that accepts PDFs, CSVs, TXT files, and CCTV event logs, normalizes them into structured evidence records, and persists them to SQLite.

---

## 2A — File Upload API

### Objective
Create a multi-format file upload API that validates file types, stores uploads safely, and creates evidence records.

### Tasks

1. Create `backend/app/api/evidence.py`:

```python
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.evidence import Evidence
from app.core.config import settings
import shutil, os, uuid

router = APIRouter()

ALLOWED_TYPES = {
    "application/pdf": "pdf",
    "text/plain": "txt",
    "text/csv": "csv",
    "video/mp4": "cctv",
    "video/x-msvideo": "cctv",
}

@router.post("/upload")
async def upload_evidence(
    file: UploadFile = File(...),
    evidence_type: str = "auto",
    db: AsyncSession = Depends(get_db)
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported file type: {file.content_type}")
    
    file_id = str(uuid.uuid4())
    ext = ALLOWED_TYPES[file.content_type]
    safe_filename = f"{file_id}.{ext}"
    save_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    evidence = Evidence(
        filename=file.filename,
        evidence_type=evidence_type if evidence_type != "auto" else ext,
        raw_text="",
        parsed_entities={},
    )
    db.add(evidence)
    await db.commit()
    await db.refresh(evidence)
    
    return {
        "evidence_id": evidence.id,
        "filename": file.filename,
        "saved_as": safe_filename,
        "status": "uploaded"
    }
```

2. Implement a background processing trigger so upload returns immediately and processing runs async.

3. Create evidence list and detail endpoints:

```python
@router.get("/list")
async def list_evidence(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Evidence).order_by(Evidence.upload_time.desc()))
    return result.scalars().all()

@router.get("/{evidence_id}")
async def get_evidence(evidence_id: int, db: AsyncSession = Depends(get_db)):
    evidence = await db.get(Evidence, evidence_id)
    if not evidence:
        raise HTTPException(404, "Evidence not found")
    return evidence
```

### Engineering Notes
- Always save with UUID filename — original filenames may contain path traversal characters
- Return immediately on upload, trigger background processing via `BackgroundTasks`
- Validate file size (reject > 100MB for hackathon stability)

### Common Mistakes
- Saving original filename directly to disk — security risk
- Blocking the upload endpoint on processing — causes frontend timeout
- Not creating the upload directory on startup

### Deliverables
- `POST /api/evidence/upload` — accepts PDF, CSV, TXT, MP4
- `GET /api/evidence/list`
- `GET /api/evidence/{id}`

---

## 2B — Evidence Normalization & Metadata Structuring

### Objective
Parse uploaded files into normalized evidence records with type classification, metadata extraction, and structured storage.

### Tasks

1. Create `backend/app/services/ingestion/normalizer.py`:

```python
import os, csv
from datetime import datetime
from app.core.config import settings

class EvidenceNormalizer:
    
    def classify_evidence(self, filename: str, content: str) -> str:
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
    
    def parse_csv_evidence(self, filepath: str) -> list[dict]:
        rows = []
        with open(filepath, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(dict(row))
        return rows
```

2. Store structured metadata in `Evidence.parsed_entities` JSON column immediately on ingestion, even before AI extraction runs.

### Deliverables
- Auto-classification working for all evidence types
- Metadata attached to every evidence record
- CSV files parsed into row arrays stored in DB

---

## 2C — Frontend Upload Interface

### Objective
Build the evidence upload UI — drag-and-drop, progress indicators, evidence type labels, and upload status.

### Tasks

1. Create `frontend/app/components/evidence/UploadZone.tsx` with Framer Motion animated drop zone
2. Show real-time upload progress using Axios `onUploadProgress`
3. After upload, trigger a poll to evidence processing status endpoint
4. Display the growing evidence list with type badges

### Deliverables
- Drag-and-drop upload zone
- Progress bar during upload
- Evidence list auto-refreshes after upload

---

# PHASE 3 — OCR + DOCUMENT UNDERSTANDING

> **Goal:** Convert PDFs, scanned documents, and image-based forensic reports into clean, structured machine-readable text for downstream AI extraction.

---

## 3A — PaddleOCR Integration

### Objective
Set up PaddleOCR to extract text from scanned PDFs and image-embedded documents with high accuracy and low hallucination risk.

### Tasks

1. Create `backend/app/services/ocr/paddle_ocr.py`:

```python
from paddleocr import PaddleOCR
import fitz  # PyMuPDF
import numpy as np
from PIL import Image
import io

class ForensicOCR:
    def __init__(self):
        self.ocr = PaddleOCR(
            use_angle_cls=True,
            lang="en",
            use_gpu=False,       # CPU-safe for hackathon
            show_log=False,
        )
    
    def extract_from_pdf(self, filepath: str) -> str:
        """Try PyMuPDF first (text PDFs), fall back to PaddleOCR (scanned)."""
        doc = fitz.open(filepath)
        full_text = ""
        
        for page_num, page in enumerate(doc):
            # Try direct text extraction
            text = page.get_text("text")
            
            if len(text.strip()) > 50:
                full_text += f"\n--- PAGE {page_num + 1} ---\n{text}"
            else:
                # Scanned page — use OCR
                ocr_text = self._ocr_page(page)
                full_text += f"\n--- PAGE {page_num + 1} (OCR) ---\n{ocr_text}"
        
        return full_text.strip()
    
    def _ocr_page(self, page) -> str:
        """Render page to image and run PaddleOCR."""
        mat = fitz.Matrix(2.0, 2.0)   # 2x zoom for better OCR accuracy
        pix = page.get_pixmap(matrix=mat)
        img_bytes = pix.tobytes("png")
        img = Image.open(io.BytesIO(img_bytes))
        img_array = np.array(img)
        
        result = self.ocr.ocr(img_array, cls=True)
        
        if not result or not result[0]:
            return ""
        
        lines = [word_info[1][0] for line in result for word_info in line]
        return "\n".join(lines)
    
    def extract_from_txt(self, filepath: str) -> str:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
```

2. Create a singleton OCR instance — PaddleOCR model loading is expensive, only do it once at startup.

3. Wrap in a service call that saves OCR output back to `Evidence.raw_text` in SQLite.

### Engineering Notes
- Load PaddleOCR model at application startup using FastAPI `lifespan` context, not on first request
- Use `Matrix(2.0, 2.0)` zoom on page rendering — this dramatically improves OCR accuracy on dense forensic documents
- For long documents (>20 pages), process page-by-page in a background task

### Common Mistakes
- Initializing PaddleOCR inside a request handler — 10–15 second delay on first request
- Forgetting `use_gpu=False` in CPU-only environments — crashes silently
- Not stripping garbled OCR output before sending to LLM (causes hallucinations)

### Deliverables
- `ForensicOCR` service extracting clean text from any PDF
- Text saved to `Evidence.raw_text`
- OCR logs showing page-by-page extraction

---

## 3B — OCR Validation & Text Cleaning

### Objective
Post-process OCR output to remove noise, fix common OCR errors, and prepare clean text for AI extraction.

### Tasks

1. Create `backend/app/services/ocr/cleaner.py`:

```python
import re

class OCRTextCleaner:
    def clean(self, raw_text: str) -> str:
        # Remove control characters
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', raw_text)
        # Collapse excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {3,}', ' ', text)
        # Fix common OCR mistakes in forensic documents
        text = text.replace('0eath', 'Death')
        text = text.replace('T|me', 'Time')
        text = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', text)  # Split merged words
        return text.strip()
    
    def compute_confidence(self, text: str) -> float:
        """Estimate OCR quality — simple heuristic."""
        words = text.split()
        if not words:
            return 0.0
        alpha_words = sum(1 for w in words if any(c.isalpha() for c in w))
        return round(alpha_words / len(words), 2)
```

2. Flag low-confidence extractions (< 0.6 score) for human review.

### Deliverables
- Cleaned OCR text stored in DB
- Confidence score stored per evidence record

---

# PHASE 4 — MULTI-LLM EXTRACTION PIPELINE

> **Goal:** Route cleaned forensic text through specialized smaller LLMs via Featherless AI to extract structured forensic entities, timestamps, injuries, locations, and digital metadata.

---

## 4A — Featherless AI Client

### Objective
Build a robust, retry-safe Featherless AI API client with model routing and JSON output enforcement.

### Tasks

1. Create `backend/app/services/llm/featherless_client.py`:

```python
import httpx, json, asyncio
from app.core.config import settings

class FeatherlessClient:
    def __init__(self):
        self.base_url = settings.FEATHERLESS_BASE_URL
        self.api_key = settings.FEATHERLESS_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
    
    async def complete(
        self,
        model: str,
        messages: list[dict],
        temperature: float = 0.1,
        max_tokens: int = 2048,
        retries: int = 3,
    ) -> str:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        for attempt in range(retries):
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=self.headers,
                        json=payload,
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
            except (httpx.TimeoutException, httpx.HTTPStatusError) as e:
                if attempt == retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)   # Exponential backoff
        
        raise RuntimeError("Featherless API exhausted retries")
    
    def parse_json_output(self, raw: str) -> dict:
        """Safely parse LLM JSON output — strip markdown fences."""
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip().rstrip("`")
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Attempt repair — find first { and last }
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start != -1 and end > start:
                return json.loads(raw[start:end])
            return {"error": "parse_failed", "raw": raw[:500]}
```

2. Define model routing constants:

```python
# backend/app/services/llm/models.py
EXTRACTION_MODELS = {
    "primary": "meta-llama/Llama-3-8B-Instruct",
    "fallback": "mistralai/Mistral-7B-Instruct-v0.3",
    "fast": "microsoft/Phi-3-mini-4k-instruct",
    "structured": "Qwen/Qwen2.5-7B-Instruct",
}

REASONING_MODELS = {
    "primary": "deepseek-ai/DeepSeek-R1",
    "advanced": "meta-llama/Llama-3-70B-Instruct",
    "fallback": "mistralai/Mixtral-8x7B-Instruct-v0.1",
}
```

### Engineering Notes
- Always use `temperature=0.1` for extraction — you want deterministic structured output, not creativity
- Never send >8K tokens to a 7B model — chunk long evidence before sending
- Cache extraction results in SQLite with `cache_key = hash(evidence_id + model + prompt_version)`

### Common Mistakes
- Sending raw OCR text without cleaning — noisy input = garbage extraction
- Not stripping markdown fences from JSON outputs — causes `json.JSONDecodeError`
- No retry logic — single API failure breaks the entire pipeline

### Deliverables
- Featherless API client with retry/backoff
- JSON parsing with fence stripping
- Model routing constants defined

---

## 4B — Forensic Entity Extraction Prompts & Pipeline

### Objective
Design specialized extraction prompts for each evidence type and run the multi-LLM extraction pipeline.

### Tasks

1. Create `backend/app/services/extraction/prompts.py`:

```python
AUTOPSY_EXTRACTION_PROMPT = """
You are a forensic data extraction system. Extract structured information from this autopsy report.

Return ONLY valid JSON with this exact structure:
{
  "deceased_name": "",
  "estimated_death_time": "",
  "death_time_confidence": "low|medium|high",
  "cause_of_death": "",
  "manner_of_death": "natural|accident|homicide|suicide|undetermined",
  "injuries": [{"location": "", "description": "", "severity": ""}],
  "postmortem_indicators": {
    "body_temperature": "",
    "rigor_mortis": "",
    "livor_mortis": "",
    "decomposition_stage": ""
  },
  "toxicology": {"findings": [], "pending": true},
  "forensic_notes": [],
  "timestamps_mentioned": []
}

AUTOPSY REPORT TEXT:
{text}
"""

WITNESS_EXTRACTION_PROMPT = """
You are a forensic data extraction system. Extract structured information from this witness statement.

Return ONLY valid JSON:
{
  "witness_name": "",
  "statement_date": "",
  "locations_mentioned": [],
  "times_mentioned": [],
  "people_mentioned": [],
  "key_observations": [],
  "alibi_claims": [],
  "contradictions_internal": [],
  "credibility_flags": []
}

WITNESS STATEMENT:
{text}
"""

GPS_EXTRACTION_PROMPT = """
Extract all location and timestamp data from this GPS/location log.

Return ONLY valid JSON:
{
  "device_id": "",
  "entries": [
    {"timestamp": "", "latitude": "", "longitude": "", "location_name": "", "speed_kmh": ""}
  ],
  "significant_locations": [],
  "movement_gaps": []
}

GPS LOG:
{text}
"""

MOBILE_METADATA_PROMPT = """
Extract all digital forensic metadata from this mobile/phone record.

Return ONLY valid JSON:
{
  "device_id": "",
  "events": [
    {"timestamp": "", "event_type": "call|sms|app|location", "detail": "", "duration_sec": ""}
  ],
  "call_logs": [],
  "app_activity": [],
  "anomalous_patterns": []
}

MOBILE METADATA:
{text}
"""
```

2. Create `backend/app/services/extraction/extractor.py`:

```python
from app.services.llm.featherless_client import FeatherlessClient
from app.services.extraction.prompts import *
from app.services.llm.models import EXTRACTION_MODELS
from app.services.ocr.cleaner import OCRTextCleaner

class ForensicExtractor:
    def __init__(self):
        self.client = FeatherlessClient()
        self.cleaner = OCRTextCleaner()
    
    def _chunk_text(self, text: str, max_chars: int = 6000) -> list[str]:
        """Split long documents into overlapping chunks."""
        chunks = []
        step = max_chars - 500   # 500 char overlap
        for i in range(0, len(text), step):
            chunks.append(text[i:i+max_chars])
        return chunks
    
    async def extract(self, evidence_type: str, text: str) -> dict:
        prompt_map = {
            "autopsy_report": AUTOPSY_EXTRACTION_PROMPT,
            "witness_statement": WITNESS_EXTRACTION_PROMPT,
            "gps_log": GPS_EXTRACTION_PROMPT,
            "mobile_metadata": MOBILE_METADATA_PROMPT,
        }
        
        prompt_template = prompt_map.get(evidence_type, AUTOPSY_EXTRACTION_PROMPT)
        
        # Use fast model for short docs, primary for long
        model = EXTRACTION_MODELS["fast"] if len(text) < 2000 else EXTRACTION_MODELS["primary"]
        
        chunks = self._chunk_text(text)
        all_results = []
        
        for chunk in chunks:
            messages = [
                {"role": "system", "content": "You are a forensic data extraction AI. Return only valid JSON."},
                {"role": "user", "content": prompt_template.format(text=chunk)}
            ]
            raw = await self.client.complete(model=model, messages=messages, temperature=0.05)
            parsed = self.client.parse_json_output(raw)
            all_results.append(parsed)
        
        # Merge multi-chunk results
        if len(all_results) == 1:
            return all_results[0]
        return self._merge_chunks(all_results)
    
    def _merge_chunks(self, results: list[dict]) -> dict:
        merged = results[0].copy()
        for r in results[1:]:
            for key, val in r.items():
                if isinstance(val, list) and key in merged:
                    merged[key] = merged[key] + val
        return merged
```

### Deliverables
- Extraction prompts for all 4 evidence types
- Multi-chunk extraction with merging
- Structured JSON stored to `Evidence.parsed_entities`

---

# PHASE 5 — CCTV INTELLIGENCE LAYER

> **Goal:** Process CCTV video files through YOLOv8 Nano to extract timestamped events, movement detections, and entry/exit events for timeline integration.

---

## 5A — YOLOv8 Nano Event Extraction

### Objective
Set up YOLOv8 Nano with OpenCV to process CCTV footage and produce structured JSON event logs.

### Tasks

1. Create `backend/app/services/cctv/yolo_processor.py`:

```python
import cv2
import json
from ultralytics import YOLO
from datetime import datetime, timedelta

class CCTVProcessor:
    def __init__(self):
        self.model = YOLO("yolov8n.pt")   # Nano model — fastest
        self.person_class_id = 0          # COCO class 0 = person
    
    def process_video(
        self,
        video_path: str,
        camera_id: str = "CAM-001",
        video_start_time: datetime = None,
        sample_rate: int = 30,           # Process every Nth frame
    ) -> list[dict]:
        
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        events = []
        frame_count = 0
        prev_person_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % sample_rate != 0:
                frame_count += 1
                continue
            
            results = self.model(frame, verbose=False, classes=[self.person_class_id])
            
            current_persons = len(results[0].boxes)
            timestamp_offset = timedelta(seconds=frame_count / fps)
            event_time = (video_start_time + timestamp_offset).isoformat() if video_start_time else f"frame_{frame_count}"
            
            # Entry event
            if current_persons > prev_person_count:
                events.append({
                    "timestamp": event_time,
                    "camera_id": camera_id,
                    "event_type": "person_entry",
                    "person_count": current_persons,
                    "confidence": float(results[0].boxes.conf.mean()) if current_persons > 0 else 0.0,
                    "frame": frame_count,
                })
            # Exit event
            elif current_persons < prev_person_count:
                events.append({
                    "timestamp": event_time,
                    "camera_id": camera_id,
                    "event_type": "person_exit",
                    "person_count": current_persons,
                    "confidence": float(results[0].boxes.conf.mean()) if current_persons > 0 else 0.0,
                    "frame": frame_count,
                })
            
            prev_person_count = current_persons
            frame_count += 1
        
        cap.release()
        return events
```

2. Create CCTV log CSV parser for when actual video isn't available:

```python
def parse_cctv_log_csv(self, filepath: str) -> list[dict]:
    """Parse pre-exported CCTV event log CSVs."""
    import csv
    events = []
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append({
                "timestamp": row.get("timestamp", ""),
                "camera_id": row.get("camera_id", ""),
                "event_type": row.get("event_type", "motion_detected"),
                "person_count": int(row.get("person_count", 0)),
                "confidence": float(row.get("confidence", 0.8)),
            })
    return events
```

### Engineering Notes
- `sample_rate=30` means 1 frame/second at 30fps — enough for event detection without overloading CPU
- YOLOv8 Nano downloads automatically on first run — ensure internet access or bundle the `.pt` file
- For hackathon demos: prepare CCTV log CSVs as fallback — faster and 100% reliable

### Common Mistakes
- Processing every frame — crashes CPU, takes hours on long videos
- Not handling `cap.read()` returning False — infinite loop
- Missing the COCO class ID mapping — detecting wrong objects

### Deliverables
- YOLO event extraction pipeline
- CSV CCTV log parser as fallback
- Structured JSON events ready for timeline engine

---

## 5B — CCTV Event API

### Objective
Expose CCTV processing via API and store events in SQLite as timeline-ready records.

### Tasks

1. `POST /api/evidence/cctv/process` — accepts video upload or CSV log, triggers async processing
2. `GET /api/evidence/cctv/{evidence_id}/events` — returns structured event list
3. Store CCTV events in `TimelineEvent` table with `source="cctv"`

### Deliverables
- CCTV processing API endpoints
- Events persisted to timeline DB

---

# PHASE 6 — TIMELINE INTELLIGENCE ENGINE

> **Goal:** Aggregate all extracted timestamps and events from every evidence source, normalize them to a unified timeline, reconstruct movement chronology, and produce graph-ready event data.

---

## 6A — Timestamp Normalization

### Objective
Parse timestamps from all evidence types into uniform UTC datetime objects, handling ambiguous formats.

### Tasks

1. Create `backend/app/services/timeline/normalizer.py`:

```python
import pandas as pd
from dateutil import parser as dateutil_parser
from datetime import datetime, timezone
import re

class TimestampNormalizer:
    
    FORENSIC_PATTERNS = [
        r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}',
        r'\d{2}/\d{2}/\d{4} \d{2}:\d{2}',
        r'\d{2}-\w{3}-\d{4} \d{2}:\d{2}',
        r'\w+ \d{1,2}, \d{4} at \d{1,2}:\d{2} [AP]M',
    ]
    
    def normalize(self, raw_timestamp: str, reference_date: str = None) -> datetime | None:
        if not raw_timestamp:
            return None
        try:
            dt = dateutil_parser.parse(raw_timestamp, fuzzy=True)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, OverflowError):
            return None
    
    def extract_timestamps_from_text(self, text: str) -> list[str]:
        found = []
        for pattern in self.FORENSIC_PATTERNS:
            matches = re.findall(pattern, text)
            found.extend(matches)
        return list(set(found))
```

### Deliverables
- Timestamp normalization working across all evidence formats
- Ambiguous timestamps flagged for review

---

## 6B — Timeline Reconstruction Engine

### Objective
Merge all events from autopsy, witness, GPS, mobile, and CCTV sources into a chronologically sorted, correlated timeline.

### Tasks

1. Create `backend/app/services/timeline/engine.py`:

```python
import pandas as pd
import networkx as nx
from datetime import datetime
from app.models.evidence import TimelineEvent
from app.services.timeline.normalizer import TimestampNormalizer

class TimelineEngine:
    def __init__(self):
        self.normalizer = TimestampNormalizer()
    
    def build_timeline(self, events: list[dict]) -> list[dict]:
        """
        events: list of dicts with keys:
          timestamp, description, source, evidence_id, confidence
        """
        df = pd.DataFrame(events)
        
        # Normalize timestamps
        df["dt"] = df["timestamp"].apply(self.normalizer.normalize)
        df = df.dropna(subset=["dt"])
        df = df.sort_values("dt")
        df["sequence_index"] = range(len(df))
        
        # Compute time gaps
        df["time_gap_minutes"] = df["dt"].diff().dt.total_seconds().div(60).fillna(0)
        
        # Flag suspicious gaps (> 2 hours with no events)
        df["is_gap_suspicious"] = df["time_gap_minutes"] > 120
        
        return df.to_dict("records")
    
    def build_investigation_graph(self, events: list[dict]) -> dict:
        """Build NetworkX graph for React Flow rendering."""
        G = nx.DiGraph()
        
        for i, event in enumerate(events):
            G.add_node(
                event["sequence_index"],
                label=event["description"][:60],
                timestamp=str(event["dt"]),
                source=event["source"],
                confidence=event.get("confidence", 0.8),
            )
            if i > 0:
                G.add_edge(events[i-1]["sequence_index"], event["sequence_index"])
        
        return {
            "nodes": [{"id": str(n), **G.nodes[n]} for n in G.nodes],
            "edges": [{"source": str(u), "target": str(v)} for u, v in G.edges],
        }
```

2. Expose `GET /api/timeline/` — returns sorted timeline with gap analysis
3. Expose `GET /api/timeline/graph` — returns node/edge structure for React Flow

### Engineering Notes
- Always sort by `dt` (normalized datetime), never by raw timestamp strings
- `time_gap_minutes > 120` is configurable — expose as query param for demo adjustability
- The NetworkX graph is the foundation for the React Flow investigation graph in the frontend

### Deliverables
- Chronologically sorted, multi-source timeline
- Gap detection and suspicious gap flagging
- React Flow compatible graph JSON

---

# PHASE 7 — CONTRADICTION DETECTION ENGINE

> **Goal:** Apply deterministic rule-based logic to detect timestamp conflicts, impossible movements, postmortem anomalies, and contradictory witness statements — with explainable, auditable outputs.

---

## 7A — Rule-Based Contradiction Validators

### Objective
Implement a library of forensic contradiction rules that run deterministically over the normalized timeline and parsed entities.

### Tasks

1. Create `backend/app/services/contradiction/engine.py`:

```python
from datetime import datetime
from dataclasses import dataclass

@dataclass
class ContradictionAlert:
    contradiction_type: str
    severity: str           # low | medium | high | critical
    description: str
    evidence_ids: list[int]
    rule_triggered: str
    confidence: float

class ContradictionEngine:
    
    def run_all_checks(self, parsed_evidence: dict, timeline: list[dict]) -> list[ContradictionAlert]:
        alerts = []
        alerts.extend(self.check_death_time_vs_digital_activity(parsed_evidence))
        alerts.extend(self.check_impossible_movement(timeline))
        alerts.extend(self.check_witness_timeline_conflicts(parsed_evidence, timeline))
        alerts.extend(self.check_postmortem_consistency(parsed_evidence))
        alerts.extend(self.check_location_impossibility(timeline))
        return sorted(alerts, key=lambda x: {"critical":0,"high":1,"medium":2,"low":3}[x.severity])
    
    def check_death_time_vs_digital_activity(self, parsed_evidence: dict) -> list[ContradictionAlert]:
        alerts = []
        autopsy = parsed_evidence.get("autopsy_report", {})
        mobile = parsed_evidence.get("mobile_metadata", {})
        
        death_time_str = autopsy.get("estimated_death_time")
        if not death_time_str or not mobile.get("events"):
            return alerts
        
        try:
            death_time = datetime.fromisoformat(death_time_str)
        except ValueError:
            return alerts
        
        for event in mobile.get("events", []):
            try:
                event_time = datetime.fromisoformat(event["timestamp"])
                if event_time > death_time:
                    alerts.append(ContradictionAlert(
                        contradiction_type="posthumous_digital_activity",
                        severity="critical",
                        description=f"Mobile {event['event_type']} at {event['timestamp']} occurs AFTER estimated death at {death_time_str}",
                        evidence_ids=[],
                        rule_triggered="death_time < phone_activity",
                        confidence=0.95,
                    ))
            except (ValueError, KeyError):
                continue
        return alerts
    
    def check_impossible_movement(self, timeline: list[dict]) -> list[ContradictionAlert]:
        """Check if movement between locations is physically impossible in the time available."""
        alerts = []
        location_events = [e for e in timeline if e.get("location")]
        
        for i in range(len(location_events) - 1):
            curr = location_events[i]
            next_ev = location_events[i + 1]
            
            time_diff_min = next_ev.get("time_gap_minutes", 0)
            
            # Crude distance estimate — flag if location names differ wildly
            if (curr.get("location") != next_ev.get("location") and time_diff_min < 5):
                alerts.append(ContradictionAlert(
                    contradiction_type="impossible_movement",
                    severity="high",
                    description=f"Location changed from '{curr['location']}' to '{next_ev['location']}' in only {time_diff_min:.1f} minutes",
                    evidence_ids=[],
                    rule_triggered="location_change_in_insufficient_time",
                    confidence=0.80,
                ))
        return alerts
    
    def check_witness_timeline_conflicts(self, parsed_evidence: dict, timeline: list[dict]) -> list[ContradictionAlert]:
        """Cross-reference witness claim timestamps against timeline events."""
        alerts = []
        witnesses = parsed_evidence.get("witness_statements", [])
        
        for witness in witnesses:
            for time_claim in witness.get("times_mentioned", []):
                # Check if any timeline event strongly contradicts this claim
                # (simplified — real implementation would do proper NLP matching)
                if "nobody" in str(witness.get("key_observations", "")).lower():
                    alerts.append(ContradictionAlert(
                        contradiction_type="witness_vs_cctv_conflict",
                        severity="medium",
                        description=f"Witness {witness.get('witness_name')} claims no one present, but CCTV shows person entry around {time_claim}",
                        evidence_ids=[],
                        rule_triggered="witness_claims_nobody_vs_cctv_person_detected",
                        confidence=0.70,
                    ))
        return alerts
    
    def check_postmortem_consistency(self, parsed_evidence: dict) -> list[ContradictionAlert]:
        alerts = []
        autopsy = parsed_evidence.get("autopsy_report", {})
        pm = autopsy.get("postmortem_indicators", {})
        
        # Example: rigor mortis fully established suggests >6 hours since death
        if "fully established" in str(pm.get("rigor_mortis", "")).lower():
            death_time = autopsy.get("estimated_death_time", "")
            # Further checks would cross-reference with discovery time
        
        return alerts
    
    def check_location_impossibility(self, timeline: list[dict]) -> list[ContradictionAlert]:
        return []   # Extended in Phase 13 with geocoding
```

2. Expose `POST /api/contradiction/analyze` — triggers full contradiction scan
3. Expose `GET /api/contradiction/alerts` — returns all alerts sorted by severity

### Engineering Notes
- Rule-based logic here is intentional — deterministic, auditable, explainable
- Each `ContradictionAlert` must include `rule_triggered` — this is what makes the system explainable
- Store alerts in SQLite `contradictions` table immediately after each scan

### Common Mistakes
- Using LLMs for contradiction detection — introduces hallucination, latency, and non-determinism
- Not sorting by severity — critical alerts must appear first in the UI
- Missing null checks — partially extracted evidence will have missing fields

### Deliverables
- 4+ active contradiction rules
- Severity classification (low/medium/high/critical)
- Explainable `rule_triggered` field per alert
- Alerts persisted to SQLite

---

# PHASE 8 — RAG INVESTIGATION MEMORY SYSTEM

> **CRITICAL PHASE.** This is what elevates the chatbot from a generic assistant to a genuine investigation intelligence system.

---

## 8A — ChromaDB Setup & Embedding Pipeline

### Objective
Initialize ChromaDB as the vector store, configure embedding models, and build the evidence chunking pipeline.

### Tasks

1. Create `backend/app/services/rag/chroma_store.py`:

```python
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from app.core.config import settings

class InvestigationVectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_PATH,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="investigation_memory",
            metadata={"hnsw:space": "cosine"}
        )
        self.embedder = SentenceTransformer("BAAI/bge-small-en-v1.5")
    
    def index_evidence(self, evidence_id: int, text: str, metadata: dict) -> int:
        chunks = self._chunk_text(text)
        documents, embeddings, metadatas, ids = [], [], [], []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"evidence_{evidence_id}_chunk_{i}"
            embedding = self.embedder.encode(chunk).tolist()
            
            documents.append(chunk)
            embeddings.append(embedding)
            metadatas.append({**metadata, "evidence_id": evidence_id, "chunk_index": i})
            ids.append(chunk_id)
        
        self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )
        return len(chunks)
    
    def retrieve(self, query: str, n_results: int = 5, filter_meta: dict = None) -> list[dict]:
        query_embedding = self.embedder.encode(query).tolist()
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_meta,
            include=["documents", "metadatas", "distances"],
        )
        
        retrieved = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            retrieved.append({
                "content": doc,
                "metadata": meta,
                "relevance_score": round(1 - dist, 3),   # cosine: 0=identical, 2=opposite
            })
        return retrieved
    
    def _chunk_text(self, text: str, chunk_size: int = 512, overlap: int = 64) -> list[str]:
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        return chunks
```

### Engineering Notes
- Use `BAAI/bge-small-en-v1.5` — excellent quality for forensic text retrieval, small enough to run locally
- Load the SentenceTransformer model ONCE at startup (singleton pattern)
- ChromaDB `PersistentClient` writes to disk — data survives server restarts during hackathon
- Index everything: raw OCR text, extracted entities, contradiction alerts, scenario summaries, CCTV events

### Common Mistakes
- Using OpenAI embeddings for RAG — creates API dependency and cost for a core component
- Chunking by character count instead of word count — splits words mid-token causing poor embeddings
- Not including `evidence_id` in metadata — retrieval results become unattributable

---

## 8B — Evidence Indexing Pipeline

### Objective
Automatically index all evidence into ChromaDB after each extraction step completes.

### Tasks

1. Create `backend/app/services/rag/indexer.py`:

```python
from app.services.rag.chroma_store import InvestigationVectorStore
import json

store = InvestigationVectorStore()  # Singleton

async def index_evidence_after_extraction(evidence_id: int, evidence_type: str, raw_text: str, parsed_entities: dict):
    """Called after OCR + extraction complete."""
    
    # Index raw OCR text
    store.index_evidence(
        evidence_id=evidence_id,
        text=raw_text,
        metadata={"source": "ocr_text", "evidence_type": evidence_type}
    )
    
    # Index extracted entities as human-readable narrative
    entity_narrative = entities_to_narrative(parsed_entities)
    store.index_evidence(
        evidence_id=evidence_id,
        text=entity_narrative,
        metadata={"source": "extracted_entities", "evidence_type": evidence_type}
    )

async def index_contradiction(contradiction_id: int, description: str, rule: str):
    store.index_evidence(
        evidence_id=contradiction_id,
        text=f"CONTRADICTION DETECTED: {description}. Rule triggered: {rule}",
        metadata={"source": "contradiction_alert"}
    )

async def index_timeline_events(events: list[dict]):
    narrative = "\n".join([f"[{e['timestamp']}] {e['description']} (Source: {e['source']})" for e in events])
    store.index_evidence(
        evidence_id=0,
        text=narrative,
        metadata={"source": "timeline"}
    )

def entities_to_narrative(entities: dict) -> str:
    """Convert structured JSON entities to natural language for better embedding."""
    parts = []
    for key, val in entities.items():
        if isinstance(val, list):
            parts.append(f"{key}: {', '.join(str(v) for v in val[:5])}")
        elif val:
            parts.append(f"{key}: {val}")
    return ". ".join(parts)
```

2. Expose `POST /api/rag/index` — triggers manual re-indexing of all evidence
3. Expose `POST /api/rag/query` — retrieves relevant context for a given query string

### Deliverables
- ChromaDB collection with all evidence indexed
- Automatic indexing triggered after every extraction step
- Contradiction alerts, timeline events, scenarios all indexed

---

## 8C — RAG Retrieval API

### Objective
Build the retrieval endpoint that powers the investigation chatbot with context injection.

### Tasks

1. `POST /api/rag/query`:

```python
@router.post("/query")
async def rag_query(query: str, n_results: int = 5, evidence_type: str = None):
    filter_meta = {"evidence_type": evidence_type} if evidence_type else None
    results = store.retrieve(query=query, n_results=n_results, filter_meta=filter_meta)
    return {
        "query": query,
        "retrieved_context": results,
        "total_retrieved": len(results),
    }
```

2. Format retrieved context into an injection-ready string for the reasoning LLM:

```python
def format_context_for_injection(retrieved: list[dict]) -> str:
    context_parts = []
    for i, item in enumerate(retrieved, 1):
        meta = item["metadata"]
        context_parts.append(
            f"[EVIDENCE {i}] Source: {meta.get('evidence_type','unknown')} | "
            f"Relevance: {item['relevance_score']}\n{item['content']}"
        )
    return "\n\n---\n\n".join(context_parts)
```

### Deliverables
- RAG query endpoint working
- Context formatted for LLM injection
- Relevance scores returned for transparency

---

# PHASE 9 — ADVANCED REASONING LAYER

> **Goal:** Orchestrate the strongest LLMs for scenario generation, investigative hypothesis synthesis, loophole analysis, and evidence-backed reasoning.

---

## 9A — Scenario Generation Engine

### Objective
Use advanced reasoning models to generate multiple investigative scenarios from all available evidence, each with supporting evidence and confidence.

### Tasks

1. Create `backend/app/services/reasoning/scenario_generator.py`:

```python
from app.services.llm.featherless_client import FeatherlessClient
from app.services.rag.chroma_store import InvestigationVectorStore
from app.services.rag.indexer import format_context_for_injection
from app.services.llm.models import REASONING_MODELS

SCENARIO_PROMPT = """
You are a senior forensic investigator AI with access to the following investigation evidence.

INVESTIGATION CONTEXT:
{context}

DETECTED CONTRADICTIONS:
{contradictions}

TIMELINE SUMMARY:
{timeline_summary}

Based on this evidence, generate 3 plausible investigative scenarios. For each scenario:
- Provide a clear scenario title
- Explain the theory of the case
- List supporting evidence
- List evidence that contradicts or weakens this scenario
- Identify remaining questions or loopholes
- Assign a confidence score (0.0 - 1.0)

Return ONLY valid JSON:
{
  "scenarios": [
    {
      "id": 1,
      "title": "",
      "theory": "",
      "supporting_evidence": [],
      "contradicting_evidence": [],
      "open_questions": [],
      "confidence": 0.0,
      "verdict": "most_likely|possible|unlikely"
    }
  ],
  "investigation_summary": "",
  "primary_lead": ""
}
"""

class ScenarioGenerator:
    def __init__(self):
        self.client = FeatherlessClient()
        self.store = InvestigationVectorStore()
    
    async def generate_scenarios(self, contradictions: list[dict], timeline_summary: str) -> dict:
        # Retrieve comprehensive evidence context
        context_results = self.store.retrieve(
            query="key forensic evidence timeline death injury suspect",
            n_results=10,
        )
        context = format_context_for_injection(context_results)
        
        contradiction_summary = "\n".join([
            f"- [{c['severity'].upper()}] {c['description']}" 
            for c in contradictions[:5]
        ])
        
        messages = [
            {"role": "system", "content": "You are an expert forensic investigator. Analyze evidence objectively. Return only valid JSON."},
            {"role": "user", "content": SCENARIO_PROMPT.format(
                context=context[:4000],
                contradictions=contradiction_summary,
                timeline_summary=timeline_summary[:1000],
            )}
        ]
        
        raw = await self.client.complete(
            model=REASONING_MODELS["primary"],
            messages=messages,
            temperature=0.3,
            max_tokens=3000,
        )
        return self.client.parse_json_output(raw)
```

2. Expose `POST /api/reasoning/scenarios` — generates and caches scenario analysis
3. Cache scenario output to SQLite with `cache_key = hash(all_evidence_ids)`

### Engineering Notes
- Temperature 0.3 for scenarios — allows some creative synthesis while staying grounded
- Limit context injection to 4000 chars — larger contexts cause degraded reasoning in mid-size models
- Cache scenarios aggressively — scenario generation is the most expensive API call

### Deliverables
- 3 scenarios generated per analysis run
- Each scenario includes supporting and contradicting evidence
- Confidence scores and verdict classification

---

## 9B — Loophole & Anomaly Analysis

### Objective
Generate a dedicated loophole analysis — gaps in the evidence, unverified alibis, and investigative blind spots.

### Tasks

1. Add loophole analysis prompt to reasoning engine:

```python
LOOPHOLE_PROMPT = """
Based on this investigation evidence:
{context}

Identify:
1. Evidence gaps (what should exist but is missing)
2. Unverified claims (assertions with no corroborating evidence)
3. Investigative blind spots (lines of inquiry not yet pursued)
4. Alternative explanations not yet explored

Return JSON:
{
  "evidence_gaps": [],
  "unverified_claims": [],
  "blind_spots": [],
  "recommended_next_steps": []
}
"""
```

### Deliverables
- Loophole analysis endpoint
- Recommended next steps stored as scenario metadata

---

# PHASE 10 — INVESTIGATION CHATBOT

> **Goal:** Build an investigation-aware, RAG-powered forensic chatbot that references evidence, explains contradictions, and provides explainable investigative reasoning.

---

## 10A — Chatbot Backend

### Objective
Implement the multi-turn RAG-powered chatbot endpoint with full conversation memory and evidence citation.

### Tasks

1. Create `backend/app/services/chatbot/agent.py`:

```python
from app.services.llm.featherless_client import FeatherlessClient
from app.services.rag.chroma_store import InvestigationVectorStore
from app.services.rag.indexer import format_context_for_injection
from app.services.llm.models import REASONING_MODELS

SYSTEM_PROMPT = """You are CHRONATRACE, an advanced forensic investigation AI assistant.

You have access to real forensic evidence from this investigation. When answering:
1. Always cite the specific evidence that supports your answer
2. Acknowledge contradictions and uncertainties explicitly  
3. Never speculate beyond what the evidence supports
4. Flag if the answer requires evidence not yet available
5. Always be transparent about confidence levels

You are an investigative assistant, not a replacement for forensic experts or legal authorities.
"""

class InvestigationChatbot:
    def __init__(self):
        self.client = FeatherlessClient()
        self.store = InvestigationVectorStore()
    
    async def respond(self, user_message: str, conversation_history: list[dict]) -> dict:
        # Retrieve relevant evidence for this specific question
        retrieved = self.store.retrieve(query=user_message, n_results=6)
        context = format_context_for_injection(retrieved)
        
        # Build message history
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        # Inject context into last user message
        context_injection = f"""
RELEVANT INVESTIGATION EVIDENCE:
{context}

INVESTIGATOR QUESTION: {user_message}
"""
        
        # Include last 6 turns of conversation for memory
        for turn in conversation_history[-6:]:
            messages.append(turn)
        
        messages.append({"role": "user", "content": context_injection})
        
        response = await self.client.complete(
            model=REASONING_MODELS["primary"],
            messages=messages,
            temperature=0.2,
            max_tokens=1500,
        )
        
        return {
            "response": response,
            "evidence_references": [r["metadata"] for r in retrieved],
            "sources_used": len(retrieved),
        }
```

2. Expose `POST /api/chatbot/message`:

```python
@router.post("/message")
async def chat(payload: ChatPayload, db: AsyncSession = Depends(get_db)):
    chatbot = InvestigationChatbot()
    result = await chatbot.respond(
        user_message=payload.message,
        conversation_history=payload.history,
    )
    return result
```

### Engineering Notes
- Always inject retrieved context fresh per message — never rely on "memory" from previous turns for evidence
- Keep conversation history to 6 turns — longer histories inflate context and degrade reasoning
- Store each chat turn in SQLite for audit trail

### Common Mistakes
- Injecting the entire ChromaDB collection into every message — context overload kills reasoning
- Not including evidence citations — the chatbot becomes unauditable
- Using the same prompt for extraction models and the chatbot — reasoning models need a different persona

### Deliverables
- Chatbot endpoint returning evidence-cited responses
- Conversation history maintained per session
- Sources used returned with every response

---

## 10B — Suggested Investigation Questions

### Objective
Auto-generate contextual question suggestions based on current investigation state.

### Tasks

1. Generate 4–6 suggested questions based on detected contradictions and open timeline gaps:

```python
SUGGESTION_PROMPT = """
Given these investigation findings:
Contradictions: {contradictions}
Open timeline gaps: {gaps}

Generate 5 investigation questions an investigator would want to ask.
Return as JSON array of strings.
"""
```

2. Cache suggestions and refresh when new evidence is indexed.

### Deliverables
- Auto-suggested questions displayed in chatbot UI
- Questions update when new evidence is added

---

# PHASE 11 — DASHBOARD & VISUALIZATION

> **Goal:** Build a production-grade forensic investigation dashboard with timeline visualization, contradiction alerts, evidence cards, scenario panels, React Flow investigation graph, and chatbot interface.

---

## 11A — Main Dashboard Layout

### Objective
Build the core dashboard layout with a forensic dark theme, navigation, and panel system.

### Tasks

1. Create `frontend/app/page.tsx` as the main dashboard:

```tsx
"use client";
import { useState } from "react";
import TimelinePanel from "@/components/timeline/TimelinePanel";
import ContradictionPanel from "@/components/contradiction/ContradictionPanel";
import EvidencePanel from "@/components/evidence/EvidencePanel";
import ScenarioPanel from "@/components/reasoning/ScenarioPanel";
import InvestigationGraph from "@/components/graph/InvestigationGraph";
import ChatbotSidebar from "@/components/chatbot/ChatbotSidebar";
import UploadZone from "@/components/evidence/UploadZone";

export default function Dashboard() {
  const [activePanel, setActivePanel] = useState<"timeline"|"graph"|"scenarios">("timeline");
  
  return (
    <div className="min-h-screen bg-forensic-bg text-white flex">
      {/* Left Sidebar — Evidence & Upload */}
      <aside className="w-72 bg-forensic-surface border-r border-forensic-border flex flex-col">
        <div className="p-4 border-b border-forensic-border">
          <h1 className="font-mono text-forensic-accent font-bold text-lg tracking-widest">
            CHRONATRACE
          </h1>
          <p className="text-forensic-muted text-xs mt-1">Forensic Intelligence System</p>
        </div>
        <UploadZone />
        <EvidencePanel />
      </aside>
      
      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Top Nav */}
        <nav className="bg-forensic-surface border-b border-forensic-border px-6 py-3 flex gap-4">
          {["timeline", "graph", "scenarios"].map(tab => (
            <button
              key={tab}
              onClick={() => setActivePanel(tab as any)}
              className={`px-4 py-2 rounded font-mono text-sm uppercase tracking-wider transition-colors ${
                activePanel === tab 
                  ? "bg-forensic-accent text-black font-bold" 
                  : "text-forensic-muted hover:text-white"
              }`}
            >
              {tab}
            </button>
          ))}
        </nav>
        
        <ContradictionPanel />  {/* Always visible alert bar */}
        
        <div className="flex-1 overflow-hidden p-6">
          {activePanel === "timeline" && <TimelinePanel />}
          {activePanel === "graph" && <InvestigationGraph />}
          {activePanel === "scenarios" && <ScenarioPanel />}
        </div>
      </main>
      
      {/* Right Sidebar — Chatbot */}
      <aside className="w-96 bg-forensic-surface border-l border-forensic-border">
        <ChatbotSidebar />
      </aside>
    </div>
  );
}
```

---

## 11B — Timeline Visualization

### Objective
Render the investigation timeline as a scrollable vertical event list with source badges, confidence bars, and suspicious gap alerts.

### Tasks

1. Create `frontend/app/components/timeline/TimelinePanel.tsx`:

```tsx
import { useEffect } from "react";
import { motion } from "framer-motion";
import { useInvestigationStore } from "@/store/investigation";
import api from "@/lib/api";

export default function TimelinePanel() {
  const { timelineEvents, setTimelineEvents } = useInvestigationStore();
  
  useEffect(() => {
    api.get("/timeline/").then(r => setTimelineEvents(r.data));
  }, []);
  
  return (
    <div className="h-full overflow-y-auto pr-2 space-y-1">
      {timelineEvents.map((event, i) => (
        <motion.div
          key={i}
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: i * 0.03 }}
          className={`flex gap-4 p-3 rounded border ${
            event.is_gap_suspicious 
              ? "border-forensic-alert bg-red-950/20" 
              : "border-forensic-border"
          }`}
        >
          <div className="w-28 text-forensic-accent font-mono text-xs shrink-0">
            {new Date(event.dt).toLocaleTimeString()}
          </div>
          <div className="flex-1">
            <p className="text-sm">{event.event_description}</p>
            <span className="text-xs text-forensic-muted mt-1 block">
              Source: {event.source}
            </span>
          </div>
          <div className="text-xs text-forensic-muted">
            {Math.round((event.confidence || 0.8) * 100)}%
          </div>
        </motion.div>
      ))}
    </div>
  );
}
```

---

## 11C — React Flow Investigation Graph

### Objective
Render the multi-source event graph with color-coded nodes by evidence source, directional edges, and interactive zoom/pan.

### Tasks

1. Create `frontend/app/components/graph/InvestigationGraph.tsx`:

```tsx
import ReactFlow, { Background, Controls, MiniMap, useNodesState, useEdgesState } from "reactflow";
import "reactflow/dist/style.css";
import { useEffect } from "react";
import api from "@/lib/api";

const SOURCE_COLORS: Record<string, string> = {
  autopsy_report: "#EF4444",
  witness_statement: "#3B82F6",
  cctv: "#8B5CF6",
  gps_log: "#10B981",
  mobile_metadata: "#F59E0B",
  default: "#6B7280",
};

export default function InvestigationGraph() {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  
  useEffect(() => {
    api.get("/timeline/graph").then(r => {
      const { nodes: rawNodes, edges: rawEdges } = r.data;
      setNodes(rawNodes.map((n: any, i: number) => ({
        id: n.id,
        position: { x: (i % 5) * 220, y: Math.floor(i / 5) * 120 },
        data: { label: n.label },
        style: {
          background: SOURCE_COLORS[n.source] || SOURCE_COLORS.default,
          color: "#fff",
          border: "none",
          borderRadius: "6px",
          fontSize: "11px",
          padding: "8px",
          maxWidth: "180px",
        }
      })));
      setEdges(rawEdges.map((e: any) => ({
        id: `${e.source}-${e.target}`,
        source: e.source,
        target: e.target,
        animated: true,
        style: { stroke: "#374151" }
      })));
    });
  }, []);
  
  return (
    <div className="h-full w-full rounded-lg overflow-hidden border border-forensic-border">
      <ReactFlow nodes={nodes} edges={edges} onNodesChange={onNodesChange} onEdgesChange={onEdgesChange} fitView>
        <Background color="#1F2937" gap={20} />
        <Controls />
        <MiniMap nodeColor={(n) => n.style?.background as string || "#6B7280"} />
      </ReactFlow>
    </div>
  );
}
```

---

## 11D — Contradiction Alert Bar & Chatbot Sidebar

### Objective
Contradiction panel shows severity-colored alerts always visible at the top. Chatbot sidebar is a full-height right panel.

### Tasks

1. Contradiction panel: horizontal scrollable bar of severity badges, clicking any opens a detail modal
2. Chatbot sidebar: message history, input box, suggested questions chips, evidence citations under each AI response
3. Evidence cards: collapsible panels showing extracted entities per evidence record

### Deliverables
- Full dashboard rendered with all panels working
- React Flow graph interactive
- Chatbot sidebar functional end-to-end

---

# PHASE 12 — CACHING & OPTIMIZATION

> **Goal:** Minimize API calls, reduce latency, and ensure demo stability through aggressive local caching, retry logic, and malformed output handling.

---

## 12A — SQLite Caching Layer

### Objective
Cache all AI outputs in SQLite so repeated requests (especially during demos) return instantly without hitting external APIs.

### Tasks

1. Create `backend/app/services/cache/cache_manager.py`:

```python
import hashlib, json
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.evidence import CachedOutput

class CacheManager:
    def make_key(self, *args) -> str:
        raw = json.dumps(args, sort_keys=True, default=str)
        return hashlib.sha256(raw.encode()).hexdigest()[:32]
    
    async def get(self, key: str, db: AsyncSession) -> dict | None:
        result = await db.execute(
            select(CachedOutput).where(CachedOutput.cache_key == key)
        )
        cached = result.scalar_one_or_none()
        if cached:
            return json.loads(cached.output)
        return None
    
    async def set(self, key: str, value: dict, db: AsyncSession):
        entry = CachedOutput(cache_key=key, output=json.dumps(value))
        db.add(entry)
        await db.commit()
```

2. Wrap every LLM call with cache check:

```python
cache_key = cache.make_key(evidence_id, "extraction", model, prompt_version="v1")
cached = await cache.get(cache_key, db)
if cached:
    return cached

result = await extractor.extract(evidence_type, text)
await cache.set(cache_key, result, db)
return result
```

### Engineering Notes
- Include a `prompt_version` in the cache key — when you update prompts, old cache entries are invalidated automatically
- Scenario generation cache is most critical — this is the slowest operation
- During demos: pre-warm the cache by running a full analysis before the presentation

---

## 12B — Error Handling & Retry Logic

### Objective
Ensure every AI call degrades gracefully — never show a blank screen during a demo.

### Tasks

1. Create `backend/app/utils/safe_call.py`:

```python
async def safe_llm_call(func, fallback_value: dict, *args, **kwargs) -> dict:
    try:
        return await func(*args, **kwargs)
    except Exception as e:
        print(f"[SAFE_CALL] LLM call failed: {e}")
        return fallback_value

# Usage:
result = await safe_llm_call(
    extractor.extract,
    fallback_value={"error": "extraction_failed", "raw": text[:200]},
    evidence_type, text
)
```

2. Frontend: show skeleton loaders during any loading state — never blank panels

### Deliverables
- Every LLM call wrapped with cache check and error fallback
- All API endpoints return 200 with error field rather than 500 during failure
- Pre-warmed demo cache

---

# PHASE 13 — TESTING & VALIDATION

> **Goal:** Validate every module independently before integration, simulate edge cases, and ensure the full pipeline works end-to-end with realistic forensic data.

---

## 13A — Synthetic Test Investigation Packet

### Objective
Create a complete synthetic investigation dataset that exercises all system modules during testing.

### Tasks

Create the following synthetic evidence files:

1. **`test_autopsy.pdf`** — Include:
   - Estimated time of death: specific datetime
   - Injuries: blunt force trauma to head
   - Postmortem indicators: rigor mortis partial, livor mortis fixed
   - Toxicology: pending

2. **`test_witness_statement.txt`** — Include:
   - Witness claims to be elsewhere at death time (alibi)
   - Mentions specific timestamps
   - States no one else was present (contradicts CCTV data)

3. **`test_gps_log.csv`**:
```csv
timestamp,latitude,longitude,location_name,speed_kmh
2024-03-15T22:15:00Z,12.9716,77.5946,Koramangala,0
2024-03-15T22:18:00Z,12.9780,77.6408,Indiranagar,85
```
   Note: 3 minutes to travel across town — **impossible movement** planted for contradiction detection.

4. **`test_mobile_metadata.csv`**:
```csv
timestamp,event_type,detail,duration_sec
2024-03-15T23:45:00Z,call,outgoing,180
2024-03-15T22:10:00Z,sms,sent,0
```
   Note: Activity after estimated death time — **posthumous digital activity** planted.

5. **`test_cctv_log.csv`**:
```csv
timestamp,camera_id,event_type,person_count,confidence
2024-03-15T22:00:00Z,CAM-001,person_entry,1,0.92
2024-03-15T22:30:00Z,CAM-001,person_exit,0,0.89
```

---

## 13B — Module-Level Tests

### Objective
Validate each service independently before integration.

### Tasks

1. **OCR Tests:**
   - Test clean PDF → direct text extraction (no OCR)
   - Test scanned PDF → PaddleOCR extraction
   - Validate output is clean string, no binary artifacts

2. **Extraction Tests:**
   - Feed `test_autopsy` text to extractor
   - Assert output contains `estimated_death_time`, `cause_of_death`, `injuries`
   - Test malformed LLM output handling (inject invalid JSON, verify fallback)

3. **Timeline Tests:**
   - Feed mixed-source events with varied timestamp formats
   - Assert chronological sort is correct
   - Assert impossible movement gap is detected

4. **Contradiction Tests:**
   - Run `ContradictionEngine` on test packet
   - Assert `posthumous_digital_activity` alert is generated (critical)
   - Assert `impossible_movement` alert is generated (high)
   - Assert at least one `witness_vs_timeline` conflict is flagged

5. **RAG Tests:**
   - Index test evidence into ChromaDB
   - Query: "What evidence contradicts the time of death?"
   - Assert relevant mobile metadata or autopsy chunk is retrieved (relevance > 0.6)
   - Query: "What does the witness say about their location?"
   - Assert witness statement chunk is top result

6. **Hallucination Guard:**
   - Ask chatbot: "Did the suspect have a gun?"
   - Assert chatbot responds with uncertainty acknowledgment, not a fabricated answer

---

## 13C — End-to-End Integration Test

### Objective
Walk the full pipeline from file upload to chatbot response using the synthetic investigation packet.

### Tasks

Run the complete pipeline in sequence:
```
Upload all 5 test files
→ OCR extracts text from all PDFs
→ Extractor runs on all evidence types
→ Timeline engine builds chronological sequence
→ Contradiction engine detects planted contradictions (all 3 must trigger)
→ All evidence indexed in ChromaDB
→ Scenario generator produces 3 scenarios
→ Chatbot answers "What is the most suspicious finding?" with evidence citations
→ Dashboard renders timeline, graph, contradictions, scenarios
```

Assert:
- All 3 planted contradictions are detected
- Chatbot response cites specific evidence
- Timeline shows 18+ events in correct order
- React Flow graph renders without error

---

# PHASE 14 — DEMO ENGINEERING & FINAL POLISH

> **Goal:** Engineer a cinematic, stable, story-driven demo experience that showcases CHRONATRACE's full investigative intelligence in under 5 minutes.

---

## 14A — Investigation Demo Packet Preparation

### Objective
Prepare a polished, realistic synthetic investigation packet that makes the demo feel like a real case.

### Tasks

1. Create the "Case: Hotel Incident" demo packet:
   - **Victim:** John Mercer, found deceased in Hotel Grandeur, Room 412
   - **Preliminary cause:** Unknown — autopsy pending
   - **Evidence available:** Autopsy report, 2 witness statements, hotel CCTV log, victim's GPS log, mobile metadata
   
2. Plant exactly these discoverable findings for maximum demo impact:
   - **Critical:** Phone activity 47 minutes after estimated death time
   - **High:** GPS shows victim in two locations simultaneously (borrowed device or spoofed GPS)
   - **High:** Witness A claims no one visited between 10PM-midnight; CCTV shows entry at 10:43PM
   - **Medium:** Rigor mortis inconsistent with reported discovery time
   
3. Pre-generate and cache all AI outputs for this packet before the demo.

4. Prepare 5 demo chatbot questions with pre-tested, high-quality responses:
   - "What evidence contradicts the estimated time of death?"
   - "Which witness statement is least consistent with the physical evidence?"
   - "What happened between 10PM and midnight according to the CCTV?"
   - "What are the three most suspicious findings in this investigation?"
   - "What evidence supports Scenario 1?"

---

## 14B — Demo Flow Engineering

### Objective
Design a 4-minute demo narrative that hits every major feature without getting lost.

### Demo Script:

```
00:00 — HOOK (20 seconds)
"Investigators receive fragmented evidence — autopsy reports, CCTV logs, 
witness statements, mobile data. CHRONATRACE transforms this into 
explainable investigative intelligence."

00:20 — EVIDENCE UPLOAD (40 seconds)
Upload all 5 demo files. Show the evidence panel populating in real time.
"CHRONATRACE automatically classifies and processes each evidence type."

01:00 — TIMELINE INTELLIGENCE (45 seconds)
Show the timeline panel with all events sorted chronologically.
"The Timeline Engine reconstructs the full chronological sequence 
across every evidence source."
Point to the 10:43PM CCTV entry event — "here's our first anomaly."

01:45 — CONTRADICTION ALERTS (45 seconds)
Switch to contradiction panel.
"Three contradictions detected." 
Click the CRITICAL alert — phone activity after death.
"Rule triggered: death_time < phone_activity. Confidence: 95%."

02:30 — AI SCENARIOS (40 seconds)
Open scenario panel.
"Advanced reasoning generates three investigative scenarios with 
supporting evidence and confidence scores."
Show Scenario 1 with evidence citations.

03:10 — INVESTIGATION CHATBOT (40 seconds)
Open chatbot. Type: "Which witness statement is least consistent?"
Let the RAG-powered response render.
"The chatbot retrieves real evidence from our indexed investigation 
memory and cites specific contradictions."

03:50 — CLOSING (10 seconds)
"CHRONATRACE: transforming fragmented forensic evidence into 
explainable investigative intelligence."
```

---

## 14C — Animation & Polish

### Objective
Add Framer Motion animations that make the interface feel alive and professional.

### Tasks

1. Dashboard entry animation — stagger all panels in with `motion.div` on mount
2. Contradiction alert badge — pulse animation on `critical` severity
3. Timeline events — slide in from left, staggered by index
4. Scenario cards — scale in with spring physics
5. Chatbot response — stream text character by character using a typewriter effect

```tsx
// Typewriter effect for chatbot responses
const [displayed, setDisplayed] = useState("");
useEffect(() => {
  let i = 0;
  const interval = setInterval(() => {
    if (i < fullText.length) {
      setDisplayed(fullText.slice(0, i + 1));
      i++;
    } else {
      clearInterval(interval);
    }
  }, 15);  // 15ms per character — fast enough to feel live
  return () => clearInterval(interval);
}, [fullText]);
```

---

## 14D — Offline Safety & Fallbacks

### Objective
Ensure the demo never fails completely, even with API issues or network instability.

### Tasks

1. Pre-generate and hardcode fallback responses for the 5 demo questions — stored in `frontend/lib/demo_fallbacks.ts`
2. If chatbot API call fails, display the pre-generated fallback response
3. SQLite cache pre-warmed with all demo outputs before presentation
4. Remove `console.error` from production build — replace with silent logging
5. Create a `DEMO_MODE=true` environment flag:
   - When enabled: skips live API calls for extraction/scenarios, serves cached data
   - When disabled: full live mode

6. Network connectivity check on app load:

```typescript
const checkBackend = async () => {
  try {
    await api.get("/health", { timeout: 2000 });
    setBackendStatus("connected");
  } catch {
    setBackendStatus("offline");
    // Silently switch to demo cache mode
  }
};
```

---

## 14E — Final Pre-Demo Checklist

```
□ Backend health endpoint returns 200
□ All 5 demo files uploaded and processed
□ All 3 planted contradictions appear in alerts panel
□ Timeline shows 15+ events in correct order
□ React Flow graph renders all nodes
□ Scenario panel shows 3 scenarios with confidence scores
□ Chatbot responds to all 5 demo questions with evidence citations
□ Framer Motion animations running smoothly
□ SQLite cache pre-warmed (all AI calls cached)
□ DEMO_MODE confirmed working as offline fallback
□ Browser zoom set to 90% for full dashboard visibility
□ Close all non-essential browser tabs
□ Charger plugged in
□ Backup: screen recording of successful demo run ready
```

---

# 🏆 FINAL ARCHITECTURE SUMMARY

```
CHRONATRACE SYSTEM MAP

[Evidence Upload] ──► [OCR Layer] ──► [Extraction LLMs] ──► [SQLite + ChromaDB]
                                                                      │
                      [CCTV YOLO] ──────────────────────────────────►│
                                                                      │
                      [Timeline Engine] ◄──────────────────────────── │
                             │                                         │
                      [Contradiction Engine] ◄────────────────────── │
                             │                                         │
                      [RAG Retrieval] ◄───────────────────────────── │
                             │
                      [Advanced Reasoning LLMs]
                             │
              ┌──────────────┼──────────────┐
              │              │              │
         [Scenarios]   [Chatbot]   [Loophole Analysis]
              │              │              │
              └──────────────┼──────────────┘
                             │
                    [Investigation Dashboard]
                  (Timeline | Graph | Chatbot | Alerts)
```

---

# 📊 PHASE COMPLETION TRACKER

| Phase | Component | Priority | Est. Hours |
|---|---|---|---|
| 1A | Repository & Monorepo | Critical | 1h |
| 1B | FastAPI + SQLite | Critical | 2h |
| 1C | Next.js + Tailwind | Critical | 2h |
| 2A | File Upload API | Critical | 2h |
| 2B | Evidence Normalization | High | 1h |
| 2C | Upload UI | High | 2h |
| 3A | PaddleOCR Integration | Critical | 3h |
| 3B | OCR Validation | Medium | 1h |
| 4A | Featherless AI Client | Critical | 2h |
| 4B | Extraction Prompts | Critical | 3h |
| 5A | YOLOv8 CCTV | High | 3h |
| 5B | CCTV API | High | 1h |
| 6A | Timestamp Normalization | Critical | 2h |
| 6B | Timeline Engine | Critical | 3h |
| 7A | Contradiction Engine | Critical | 4h |
| 8A | ChromaDB + Embeddings | Critical | 3h |
| 8B | Evidence Indexing | Critical | 2h |
| 8C | RAG Retrieval API | Critical | 1h |
| 9A | Scenario Generator | High | 3h |
| 9B | Loophole Analysis | Medium | 1h |
| 10A | Chatbot Backend | Critical | 3h |
| 10B | Suggested Questions | Low | 1h |
| 11A | Dashboard Layout | Critical | 3h |
| 11B | Timeline Panel | Critical | 2h |
| 11C | React Flow Graph | High | 3h |
| 11D | Chatbot UI + Alerts | Critical | 3h |
| 12A | SQLite Caching | Critical | 2h |
| 12B | Error Handling | Critical | 2h |
| 13A | Test Investigation Packet | Critical | 2h |
| 13B | Module Tests | High | 3h |
| 13C | E2E Integration Test | Critical | 2h |
| 14A | Demo Packet | Critical | 2h |
| 14B | Demo Flow | Critical | 1h |
| 14C | Animation Polish | Medium | 3h |
| 14D | Offline Safety | Critical | 2h |
| 14E | Pre-Demo Checklist | Critical | 1h |

**Total Estimated Hours: ~72h**
**Recommended Team:** 3–4 engineers over 48h hackathon

---

> *"A forensic intelligence system is only as powerful as its ability to explain its reasoning. Every conclusion CHRONATRACE reaches is traceable to a specific piece of evidence, a specific rule, or a specific extraction. That is the difference between an AI tool and an AI that investigators can trust."*
>
> — CHRONATRACE Engineering Philosophy

---

**END OF ROADMAP**
