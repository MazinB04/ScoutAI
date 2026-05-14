import chromadb
from typing import List, Dict, Any
from backend.config import settings
from backend.utils import logger
import uuid

class VectorStore:
    def __init__(self, collection_name: str = "research_context", memory_collection: str = "research_memory"):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        self.collection = self.client.get_or_create_collection(name=collection_name)
        self.memory_collection = self.client.get_or_create_collection(name=memory_collection)
        logger.info(f"Initialized VectorStore with collections at {settings.CHROMA_PERSIST_DIRECTORY}")

    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]], ids: List[str] = None):
        if not ids:
            ids = [str(uuid.uuid4()) for _ in texts]
        
        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"Added {len(texts)} documents to vector store.")

    def add_memory(self, query: str, report: str):
        """Stores a completed research report in the agent's memory."""
        self.memory_collection.add(
            documents=[report],
            metadatas=[{"query": query}],
            ids=[str(uuid.uuid4())]
        )
        logger.info("Saved final report to agent memory.")

    def search_memory(self, query: str, n_results: int = 2) -> List[Dict[str, Any]]:
        """Retrieves similar past research tasks."""
        results = self.memory_collection.query(
            query_texts=[query],
            n_results=n_results
        )
        output = []
        if results['documents'] and len(results['documents']) > 0:
            docs = results['documents'][0]
            metas = results['metadatas'][0] if 'metadatas' in results and results['metadatas'] else [{}] * len(docs)
            for doc, meta in zip(docs, metas):
                output.append({
                    "content": doc,
                    "metadata": meta
                })
        return output

    def similarity_search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        output = []
        if results['documents'] and len(results['documents']) > 0:
            docs = results['documents'][0]
            metas = results['metadatas'][0] if 'metadatas' in results and results['metadatas'] else [{}] * len(docs)
            for doc, meta in zip(docs, metas):
                output.append({
                    "content": doc,
                    "metadata": meta
                })
        return output

    def clear(self):
        """Clears the collection - useful for fresh searches"""
        try:
            self.client.delete_collection(self.collection.name)
            self.collection = self.client.create_collection(name=self.collection.name)
            logger.info("Cleared vector store collection.")
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
