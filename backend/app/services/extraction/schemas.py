from pydantic import BaseModel, Field
from typing import List, Optional

class ExtractedEntity(BaseModel):
    entity_type: str = Field(..., description="Type of entity: injury, timestamp, location, weapon, witness_reference, environmental_observation, device_identifier, metadata_entity, medical_finding, gps_indicator")
    value: str = Field(..., description="The exact text or normalized value of the entity")
    confidence: float = Field(..., description="LLM self-reported confidence score between 0.0 and 1.0")
    source_page: int = Field(default=1, description="The page number where this entity was found")

class ForensicExtractionResult(BaseModel):
    entities: List[ExtractedEntity] = Field(default_factory=list)
