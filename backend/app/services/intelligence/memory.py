import chromadb
from chromadb.utils import embedding_functions
from app.core.config import settings
import os

class InvestigationMemory:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(InvestigationMemory, cls).__new__(cls)
            cls._instance._init_chroma()
        return cls._instance

    def _init_chroma(self):
        if not os.path.exists(settings.CHROMA_DB_DIR):
            os.makedirs(settings.CHROMA_DB_DIR)
        
        self.client = chromadb.PersistentClient(path=settings.CHROMA_DB_DIR)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        
        # Collection for general evidence snippets
        self.evidence_collection = self.client.get_or_create_collection(
            name="evidence_memory", 
            embedding_function=self.embedding_fn
        )
        
        # Collection for contradictions (high weight)
        self.contradiction_collection = self.client.get_or_create_collection(
            name="contradiction_memory",
            embedding_function=self.embedding_fn
        )

    def add_evidence(self, evidence_id: str, text: str, metadata: dict):
        # Truncate text for indexing
        self.evidence_collection.add(
            ids=[evidence_id],
            documents=[text[:5000]],
            metadatas=[metadata]
        )

    def add_contradiction(self, contradiction_id: str, text: str, metadata: dict):
        self.contradiction_collection.add(
            ids=[contradiction_id],
            documents=[text],
            metadatas=[metadata]
        )

    def query(self, query_text: str, n_results: int = 5):
        # Retrieve from both collections
        evidence_results = self.evidence_collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        
        contradiction_results = self.contradiction_collection.query(
            query_texts=[query_text],
            n_results=3
        )
        
        return {
            "evidence": evidence_results,
            "contradictions": contradiction_results
        }
