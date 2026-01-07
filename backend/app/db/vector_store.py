import os
import json
import asyncio
from typing import List, Dict, Any
import numpy as np

from ..config import settings

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class VectorStore:
    def __init__(self):
        self.store_path = settings.vector_store_path
        os.makedirs(self.store_path, exist_ok=True)

        # Initialize sentence transformer
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
                self.embedding_dim = 384  # Dimension for all-MiniLM-L6-v2
                print(f"✓ Sentence transformer loaded successfully (dim: {self.embedding_dim})")
            except Exception as e:
                print(f"⚠ Failed to load sentence transformer: {e}")
                self.model = None
                self.embedding_dim = 128  # Fallback dimension
        else:
            print("⚠ Sentence transformers not available, using fallback embeddings")
            self.model = None
            self.embedding_dim = 128  # Fallback dimension

        # Initialize FAISS index
        if FAISS_AVAILABLE:
            self.index = faiss.IndexFlatIP(self.embedding_dim)  # Inner product (cosine similarity)
        else:
            self.index = None

        self.documents = []
        self.metadata = []

        # Load existing data
        self._load_store()

    async def add_documents(self, chunks: List[str], metadata: Dict[str, Any]) -> None:
        """
        Add documents to the vector store
        """
        if not chunks:
            return

        # Generate embeddings for all chunks
        embeddings = self._generate_embeddings(chunks)

        # Add to FAISS index if available
        if FAISS_AVAILABLE and self.index is not None:
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            self.index.add(embeddings)

        # Store document data
        for i, chunk in enumerate(chunks):
            doc_entry = {
                "text": chunk,
                "embedding": embeddings[i].tolist() if i < len(embeddings) else [],
                "metadata": metadata,
                "index": len(self.documents) + i
            }
            self.documents.append(doc_entry)

        # Save to disk
        self._save_store()

    async def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents
        """
        if not self.documents:
            return []

        # Generate query embedding
        query_embedding = self._generate_embeddings([query])[0].reshape(1, -1)

        if FAISS_AVAILABLE and self.index is not None:
            # Normalize query embedding for cosine similarity
            faiss.normalize_L2(query_embedding)

            # Search FAISS index
            scores, indices = self.index.search(query_embedding, min(top_k, len(self.documents)))

            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.documents):
                    doc = self.documents[idx]
                    results.append({
                        "text": doc["text"],
                        "metadata": doc["metadata"],
                        "score": float(score)
                    })
        else:
            # Fallback to brute force search if FAISS not available
            all_embeddings = np.array([doc["embedding"] for doc in self.documents])
            query_embedding_flat = query_embedding.flatten()

            # Calculate cosine similarities
            similarities = []
            for i, doc_emb in enumerate(all_embeddings):
                similarity = np.dot(query_embedding_flat, doc_emb) / (
                    np.linalg.norm(query_embedding_flat) * np.linalg.norm(doc_emb)
                )
                similarities.append((i, similarity))

            # Sort by similarity
            similarities.sort(key=lambda x: x[1], reverse=True)
            top_results = similarities[:top_k]

            results = []
            for idx, score in top_results:
                doc = self.documents[idx]
                results.append({
                    "text": doc["text"],
                    "metadata": doc["metadata"],
                    "score": float(score)
                })

        return results

    async def delete_documents(self, filename: str) -> None:
        """
        Delete documents by filename
        """
        self.documents = [
            doc for doc in self.documents
            if doc.get("metadata", {}).get("filename") != filename
        ]
        self._save_store()

    def _generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for list of texts using sentence transformers
        """
        try:
            if SENTENCE_TRANSFORMERS_AVAILABLE and self.model is not None:
                # Use sentence transformers for proper embeddings
                embeddings = self.model.encode(texts, convert_to_numpy=True)
                return embeddings
            else:
                print("⚠ Using fallback hash-based embeddings")
        except Exception as e:
            print(f"⚠ Error generating embeddings with sentence transformers: {e}, using fallback")

        # Fallback to simple hash-based embeddings
        embeddings = []
        for text in texts:
            import hashlib
            hash_obj = hashlib.md5(text.encode())
            hash_bytes = hash_obj.digest()

            # Convert to numpy array of floats and pad/truncate to embedding_dim
            embedding = np.array([float(b) for b in hash_bytes])
            if len(embedding) < self.embedding_dim:
                # Pad with zeros
                embedding = np.pad(embedding, (0, self.embedding_dim - len(embedding)))
            else:
                # Truncate
                embedding = embedding[:self.embedding_dim]

            # Normalize
            embedding = embedding / np.linalg.norm(embedding)
            embeddings.append(embedding)

        return np.array(embeddings)

    def _save_store(self) -> None:
        """Save vector store to disk"""
        store_data = {
            "documents": self.documents,
            "embedding_dim": self.embedding_dim
        }

        # Save document data
        with open(os.path.join(self.store_path, "store.json"), "w") as f:
            json.dump(store_data, f, indent=2)

        # Save FAISS index if available
        if FAISS_AVAILABLE and self.index is not None:
            index_path = os.path.join(self.store_path, "faiss_index.idx")
            faiss.write_index(self.index, index_path)

    def _load_store(self) -> None:
        """Load vector store from disk"""
        store_file = os.path.join(self.store_path, "store.json")

        if os.path.exists(store_file):
            try:
                with open(store_file, "r") as f:
                    store_data = json.load(f)
                    self.documents = store_data.get("documents", [])
                    self.embedding_dim = store_data.get("embedding_dim", 384)
            except Exception as e:
                print(f"Error loading vector store: {e}")
                self.documents = []

        # Load FAISS index if available
        if FAISS_AVAILABLE:
            index_path = os.path.join(self.store_path, "faiss_index.idx")
            if os.path.exists(index_path):
                try:
                    self.index = faiss.read_index(index_path)
                except Exception as e:
                    print(f"Error loading FAISS index: {e}")
                    # Recreate index if loading fails
                    self.index = faiss.IndexFlatIP(self.embedding_dim)
            else:
                # Create new index if none exists
                self.index = faiss.IndexFlatIP(self.embedding_dim)
