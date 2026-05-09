import { create } from 'zustand';

// Define types for state variables
export interface Evidence {
  evidence_id: string;
  case_id: string;
  source_type: string;
  file_type: string;
  timestamp: string | null;
  raw_text: string;
  file_metadata: Record<string, any>;
  entities: any[];
  source_path: string;
  ingestion_status: string;
  created_at: string;
}

interface TimelineEvent {
  id: number;
  evidence_id: string;
  timestamp: string;
  event_description: string;
  source: string;
  confidence: number;
}

interface Contradiction {
  id: number;
  contradiction_type: string;
  description: string;
  evidence_ids: string[];
  severity: string;
}

interface Scenario {
  id: number;
  title: string;
  hypothesis: string;
  supporting_evidence: string[];
  refuting_evidence: string[];
  confidence: number;
}

interface InvestigationStore {
  evidenceList: Evidence[];
  timelineEvents: TimelineEvent[];
  contradictions: Contradiction[];
  scenarios: Scenario[];
  activeEvidenceId: string | null;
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
