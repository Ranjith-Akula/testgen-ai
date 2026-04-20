from typing import List, Dict, Any, Optional
import os
import hashlib
from datetime import datetime

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from config import settings
from .file_parser import file_parser_service


class RAGService:
    """Service for RAG (Retrieval-Augmented Generation) operations"""

    def __init__(self):
        self.client: Optional[chromadb.Client] = None
        self.collection: Optional[chromadb.Collection] = None
        self.embedding_model: Optional[SentenceTransformer] = None
        self._initialized = False

    async def initialize(self):
        """Initialize the RAG service"""
        if self._initialized:
            return

        # Initialize embedding model
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)

        # Initialize ChromaDB
        chroma_settings = Settings(
            persist_directory=settings.CHROMA_PERSIST_DIR,
            anonymized_telemetry=False
        )
        self.client = chromadb.Client(chroma_settings)

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

        self._initialized = True

    def _generate_chunk_id(self, content: str, index: int) -> str:
        """Generate unique ID for a chunk"""
        hash_input = f"{content}:{index}:{datetime.now().isoformat()}"
        return hashlib.sha256(hash_input.encode()).hexdigest()

    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0

        while start < len(text):
            end = start + settings.CHUNK_SIZE
            chunk = text[start:end]

            # Try to break at sentence boundary
            if end < len(text):
                last_period = chunk.rfind(".")
                last_newline = chunk.rfind("\n")
                break_point = max(last_period, last_newline)
                if break_point > start + settings.CHUNK_SIZE // 2:
                    chunk = text[start:break_point + 1]

            chunks.append(chunk.strip())
            start += settings.CHUNK_SIZE - settings.CHUNK_OVERLAP

        return chunks

    async def add_document(self, file_path: str, metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """Add a document to the vector store"""
        if not self._initialized:
            await self.initialize()

        # Parse file
        content = await file_parser_service.parse_file(file_path)

        # Chunk content
        chunks = self._chunk_text(content)

        # Generate embeddings
        embeddings = self.embedding_model.encode(chunks).tolist()

        # Prepare metadata
        file_metadata = metadata or {}
        file_metadata["source"] = os.path.basename(file_path)
        file_metadata["added_at"] = datetime.now().isoformat()

        # Add to collection
        ids = [self._generate_chunk_id(chunk, i) for i, chunk in enumerate(chunks)]
        metadatas = [file_metadata.copy() for _ in chunks]

        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )

        return {
            "chunks_added": len(chunks),
            "document": file_metadata["source"]
        }

    async def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """Search for relevant document chunks"""
        if not self._initialized:
            await self.initialize()

        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()

        # Search
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where=filter_metadata
        )

        # Format results
        formatted = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                formatted.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results.get("distances") else 0
                })

        return formatted

    async def get_context(
        self,
        query: str,
        max_chunks: int = 5
    ) -> str:
        """Get context string for LLM from search results"""
        results = await self.search(query, n_results=max_chunks)

        if not results:
            return ""

        context_parts = []
        for i, result in enumerate(results, 1):
            context_parts.append(f"[Source {i}]: {result['content']}")

        return "\n\n".join(context_parts)

    async def delete_document(self, source: str) -> int:
        """Delete all chunks from a document source"""
        if not self._initialized:
            await self.initialize()

        # Get all IDs for this source
        results = self.collection.get(
            where={"source": source}
        )

        if results["ids"]:
            self.collection.delete(ids=results["ids"])
            return len(results["ids"])

        return 0

    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in the store"""
        if not self._initialized:
            await self.initialize()

        results = self.collection.get(include=["metadatas"])

        # Group by source
        sources = {}
        if results["metadatas"]:
            for metadata in results["metadatas"]:
                source = metadata.get("source", "unknown")
                if source not in sources:
                    sources[source] = {
                        "source": source,
                        "chunk_count": 0,
                        "added_at": metadata.get("added_at")
                    }
                sources[source]["chunk_count"] += 1

        return list(sources.values())


# Singleton instance
rag_service = RAGService()


async def initialize_rag():
    """Initialize RAG service on startup"""
    await rag_service.initialize()
