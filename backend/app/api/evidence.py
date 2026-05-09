from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.models.evidence import Evidence
from app.core.config import settings
from app.services.ingestion.normalizer import EvidenceNormalizer
from app.services.ocr.orchestrator import OCRService
from app.services.extraction.orchestrator import ExtractionService
from app.services.cctv.yolo_service import CCTVIntelligenceService
from app.services.intelligence.memory import InvestigationMemory
import shutil
import os
import uuid
import datetime

router = APIRouter()

ALLOWED_TYPES = {
    "application/pdf": "pdf",
    "text/plain": "txt",
    "text/csv": "csv",
    "application/json": "json",
    "image/png": "png",
    "image/jpeg": "jpg",
    "video/mp4": "mp4",
    "video/x-msvideo": "mp4"
}

normalizer = EvidenceNormalizer()
ocr_service = OCRService()
extraction_service = ExtractionService()
cctv_service = CCTVIntelligenceService()
memory = InvestigationMemory()

async def process_evidence_background(evidence_id: str, filepath: str, file_type: str, db: AsyncSession):
    if file_type == "mp4":
        evidence = await db.get(Evidence, evidence_id)
        if evidence:
            evidence.ingestion_status = "cctv_processing"
            await db.commit()
            
        cctv_result = cctv_service.process_video(filepath, evidence_id)
        
        evidence = await db.get(Evidence, evidence_id)
        if evidence:
            metadata = dict(evidence.file_metadata) if evidence.file_metadata else {}
            metadata["cctv_cache_key"] = cctv_result.get("cache_key")
            metadata["cctv_duration_ms"] = cctv_result.get("duration_ms")
            metadata["cctv_events_found"] = len(cctv_result.get("events", []))
            evidence.file_metadata = metadata
            evidence.ingestion_status = "cctv_completed" if cctv_result["status"] == "success" else "cctv_failed"
            await db.commit()
            
    else:
        evidence = await db.get(Evidence, evidence_id)
        if evidence:
            evidence.ingestion_status = "ocr_processing"
            await db.commit()
            
        ocr_result = ocr_service.extract_text(filepath, file_type)
        
        evidence = await db.get(Evidence, evidence_id)
        if evidence:
            evidence.raw_text = ocr_result["raw_text"]
            
            metadata = dict(evidence.file_metadata) if evidence.file_metadata else {}
            metadata["ocr_confidence"] = ocr_result["ocr_confidence"]
            metadata["ocr_source"] = ocr_result["ocr_source"]
            metadata["pages_processed"] = ocr_result["pages_processed"]
            metadata["fallback_reason"] = ocr_result["fallback_reason"]
            metadata["duration_ms"] = ocr_result["duration_ms"]
            
            evidence.file_metadata = metadata
            evidence.ingestion_status = "ocr_completed" if ocr_result["ocr_status"] == "success" else "ocr_failed"
            await db.commit()
            
            if ocr_result["ocr_status"] == "success" and ocr_result["raw_text"]:
                evidence.ingestion_status = "extracting"
                await db.commit()
                
                extract_result = extraction_service.extract_entities(
                    raw_text=ocr_result["raw_text"],
                    evidence_id=evidence_id,
                    ocr_confidence=ocr_result["ocr_confidence"]
                )
                
                evidence = await db.get(Evidence, evidence_id)
                if evidence:
                    if extract_result["status"] == "success":
                        evidence.entities = extract_result["entities"]
                    
                    metadata = dict(evidence.file_metadata)
                    metadata["extraction_status"] = extract_result["status"]
                    metadata["extraction_version"] = extract_result.get("version")
                    metadata["extraction_duration_ms"] = extract_result.get("duration_ms")
                    metadata["extraction_cache_key"] = extract_result.get("cache_key")
                    if extract_result.get("error"):
                        metadata["extraction_error"] = extract_result["error"]
                    
                    evidence.file_metadata = metadata
                    evidence.ingestion_status = "extraction_completed" if extract_result["status"] == "success" else "extraction_failed"
                    await db.commit()
                    
                    if extract_result["status"] == "success":
                        # Index into RAG memory
                        memory.add_evidence(
                            evidence_id=evidence_id,
                            text=ocr_result["raw_text"],
                            metadata={"evidence_id": evidence_id, "source_type": evidence.source_type}
                        )

@router.post("/upload")
async def upload_evidence(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    case_id: str = "default_case",
    db: AsyncSession = Depends(get_db)
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported file type: {file.content_type}")
    
    file_id = str(uuid.uuid4())
    ext = ALLOWED_TYPES[file.content_type]
    safe_filename = f"{file_id}.{ext}"
    
    if not os.path.exists(settings.UPLOAD_DIR):
        os.makedirs(settings.UPLOAD_DIR)
        
    save_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Normalization
    source_type = normalizer.classify_evidence(file.filename)
    metadata = normalizer.extract_metadata(save_path)
    metadata["original_filename"] = file.filename
    
    evidence = Evidence(
        evidence_id=file_id,
        case_id=case_id,
        source_type=source_type,
        file_type=ext,
        timestamp=datetime.datetime.utcnow(),
        raw_text="",
        file_metadata=metadata,
        entities=[],
        source_path=save_path,
        ingestion_status="uploaded"
    )
    db.add(evidence)
    await db.commit()
    await db.refresh(evidence)
    
    # Trigger parsing
    background_tasks.add_task(process_evidence_background, file_id, save_path, ext, db)
    
    return {
        "evidence_id": evidence.evidence_id,
        "filename": file.filename,
        "source_type": source_type,
        "status": "uploaded"
    }

@router.get("/list")
async def list_evidence(
    source_type: str = None, 
    case_id: str = None, 
    db: AsyncSession = Depends(get_db)
):
    query = select(Evidence).order_by(Evidence.created_at.desc())
    if source_type:
        query = query.where(Evidence.source_type == source_type)
    if case_id:
        query = query.where(Evidence.case_id == case_id)
    
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{evidence_id}")
async def get_evidence(evidence_id: str, db: AsyncSession = Depends(get_db)):
    evidence = await db.get(Evidence, evidence_id)
    if not evidence:
        raise HTTPException(404, "Evidence not found")
    return evidence
