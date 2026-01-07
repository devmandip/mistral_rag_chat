import os
import asyncio
from typing import List, Dict, Any
import numpy as np

try:
    import pdfplumber
    PDF_LIBRARY = "pdfplumber"
except ImportError:
    try:
        import PyPDF2
        PDF_LIBRARY = "PyPDF2"
    except ImportError:
        PDF_LIBRARY = None

from ..config import settings
from ..db.vector_store import VectorStore


class RAGService:
    def __init__(self):
        self.vector_store = VectorStore()
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap

    async def ingest_document(self, file_path: str) -> None:
        """
        Ingest a PDF document into the vector store
        """
        try:
            # Extract text from PDF (placeholder - would need pypdf2 or similar)
            # For now, we'll create a simple text extraction
            text = await self._extract_text_from_pdf(file_path)

            # Chunk the text
            chunks = self._chunk_text(text)

            # Add to vector store
            metadata = {
                "filename": os.path.basename(file_path),
                "file_path": file_path
            }

            await self.vector_store.add_documents(chunks, metadata)

        except Exception as e:
            raise Exception(f"Failed to ingest document {file_path}: {str(e)}")

    async def retrieve_context(self, query: str, top_k: int = 5) -> str:
        """
        Retrieve relevant context for a query
        """
        try:
            results = await self.vector_store.search(query, top_k=top_k)

            if not results:
                return ""

            # Combine relevant chunks
            context_parts = []
            for result in results:
                chunk_text = result.get("text", "")
                filename = result.get("metadata", {}).get("filename", "unknown")
                context_parts.append(f"From {filename}:\n{chunk_text}")

            return "\n\n".join(context_parts)

        except Exception as e:
            print(f"Error retrieving context: {str(e)}")
            return ""

    async def delete_document(self, filename: str) -> None:
        """
        Delete a document from the vector store
        """
        try:
            await self.vector_store.delete_documents(filename=filename)
        except Exception as e:
            raise Exception(f"Failed to delete document {filename}: {str(e)}")

    async def _extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF using available libraries
        """
        if PDF_LIBRARY is None:
            raise Exception("No PDF processing library available. Please install pdfplumber or PyPDF2")

        try:
            # Run PDF extraction in a thread pool to avoid blocking the event loop
            import asyncio
            if PDF_LIBRARY == "pdfplumber":
                text = await asyncio.get_event_loop().run_in_executor(None, self._extract_with_pdfplumber, file_path)
            elif PDF_LIBRARY == "PyPDF2":
                text = await asyncio.get_event_loop().run_in_executor(None, self._extract_with_pypdf2, file_path)
            else:
                raise Exception("No suitable PDF library found")
            return text
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")

    def _extract_with_pdfplumber(self, file_path: str) -> str:
        """
        Extract text using pdfplumber
        """
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()

    def _extract_with_pypdf2(self, file_path: str) -> str:
        """
        Extract text using PyPDF2
        """
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()

    def _chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks with overlap
        """
        words = text.split()
        chunks = []

        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk = words[i:i + self.chunk_size]
            chunks.append(" ".join(chunk))

        return chunks
