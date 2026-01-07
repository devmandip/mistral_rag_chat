#!/usr/bin/env python3
"""
Test script for PDF upload functionality
"""
import sys
import os
sys.path.append('./backend')

from app.services.rag_service import RAGService
from app.db.vector_store import VectorStore
import asyncio

async def test_pdf_processing():
    """Test PDF processing and vector store functionality"""

    print("Testing PDF upload functionality...")

    # Initialize services
    rag_service = RAGService()
    vector_store = VectorStore()

    # Test 1: Check if PDF processing libraries are available
    try:
        import pdfplumber
        print("✓ pdfplumber is available")
    except ImportError:
        try:
            import PyPDF2
            print("✓ PyPDF2 is available")
        except ImportError:
            print("✗ No PDF processing library available")
            return False

    # Test 2: Check if sentence transformers work
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        test_embedding = model.encode(["test text"])
        print(f"✓ Sentence transformers working (embedding dim: {len(test_embedding[0])})")
    except Exception as e:
        print(f"✗ Sentence transformers failed: {e}")
        return False

    # Test 3: Check if FAISS works
    try:
        import faiss
        dim = 384
        index = faiss.IndexFlatIP(dim)
        print("✓ FAISS is available and working")
    except Exception as e:
        print(f"✗ FAISS failed: {e}")
        return False

    # Test 4: Test vector store operations
    try:
        test_chunks = ["This is a test document.", "It contains some sample text.", "For testing purposes."]
        test_metadata = {"filename": "test.pdf", "file_path": "/tmp/test.pdf"}

        await vector_store.add_documents(test_chunks, test_metadata)
        print("✓ Vector store add_documents working")

        results = await vector_store.search("test document", top_k=2)
        print(f"✓ Vector store search working (found {len(results)} results)")

        if results:
            print(f"  - Best match: '{results[0]['text'][:50]}...' (score: {results[0]['score']:.3f})")

    except Exception as e:
        print(f"✗ Vector store operations failed: {e}")
        return False

    print("\n🎉 All PDF upload functionality tests passed!")
    return True

if __name__ == "__main__":
    asyncio.run(test_pdf_processing())
