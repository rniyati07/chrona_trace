import httpx
import json
from app.core.config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.evidence import Evidence, TimelineEvent, Contradiction
from app.services.intelligence.ranker import CorrelationMapper

class ScenarioEngine:
    def __init__(self):
        self.api_key = settings.FEATHERLESS_API_KEY
        self.base_url = settings.FEATHERLESS_BASE_URL
        self.model = "meta-llama/Meta-Llama-3-8B-Instruct"
        self.correlator = CorrelationMapper()

    async def generate_intelligence(self, db: AsyncSession):
        timeline_res = await db.execute(select(TimelineEvent).order_by(TimelineEvent.timestamp.asc()))
        timeline = timeline_res.scalars().all()
        
        contradiction_res = await db.execute(select(Contradiction))
        contradictions = contradiction_res.scalars().all()
        
        correlations = await self.correlator.get_correlations(db)
        
        timeline_ctx = "\n".join([f"[{e.timestamp}] {e.event_description} (Source: {e.source})" for e in timeline[:20]])
        contradiction_ctx = "\n".join([f"CONFLICT: {c.description} (Severity: {c.severity})" for c in contradictions])
        correlation_ctx = "\n".join([f"CORRELATION: '{c['entity']}' found in {c['count']} sources" for c in correlations[:5]])
        
        system_prompt = f"""You are the CHRONATRACE Lead Forensic Profiler.
Your task is to synthesize all available forensic data into actionable investigative intelligence.

INPUT DATA:
TIMELINE:
{timeline_ctx}

CONTRADICTIONS:
{contradiction_ctx}

CORRELATIONS:
{correlation_ctx}

REQUIRED OUTPUT:
You must return a valid JSON object with the following structure:
{{
  "scenarios": [
    {{
      "title": "Short Scenario Title",
      "narrative": "A detailed evidence-grounded narrative explaining this possibility.",
      "supporting_evidence": ["ev_id1", "ev_id2"],
      "conflict_points": ["Description of conflicts in this scenario"]
    }}
  ],
  "global_summary": "A comprehensive forensic summary of the entire case as it stands.",
  "top_observations": ["Brief forensic finding 1", "Brief forensic finding 2"]
}}

STRICT RULES:
1. Generate exactly 3-5 scenarios.
2. Every claim must be grounded in the provided input.
3. If data is missing or conflicting, highlight it as an 'investigative pivot.'
4. Do NOT hallucinate. Use 'Uncertain' if evidence is weak.
"""

        try:
            if not self.api_key or self.api_key == "dummy_key_for_now":
                return {
                    "scenarios": [
                        {
                            "title": "Scenario 1: Premeditated Entry",
                            "narrative": "The correlation of weapon-related entities across witness statements and CCTV detection suggesting carrying of heavy objects.",
                            "supporting_evidence": ["ev-1", "ev-2"],
                            "conflict_points": ["Discrepancy in witness report on arrival time."]
                        }
                    ],
                    "global_summary": "Primary focus on the spatial contradiction at 14:00.",
                    "top_observations": ["Multiple correlations for 'Red Truck'", "Inconsistent timeline at the scene entry point"]
                }
            else:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers={"Authorization": f"Bearer {self.api_key}"},
                        json={
                            "model": self.model,
                            "messages": [{"role": "system", "content": system_prompt}],
                            "temperature": 0.2
                        },
                        timeout=60.0
                    )
                    response.raise_for_status()
                    # Llama might return markdown wrapper, need to clean
                    content = response.json()["choices"][0]["message"]["content"]
                    if "```json" in content:
                        content = content.split("```json")[1].split("```")[0].strip()
                    elif "```" in content:
                        content = content.split("```")[1].split("```")[0].strip()
                    return json.loads(content)
        except Exception as e:
            return {"error": str(e)}
