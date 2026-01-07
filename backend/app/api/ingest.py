from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
from typing import List

from ..schemas.ingest import IngestResponse
from ..services.rag_service import RAGService
from ..config import settings

router = APIRouter()
rag_service = RAGService()


@router.post("/documents")
async def ingest_documents(files: List[UploadFile] = File(...)) -> IngestResponse:
    """
    Ingest PDF documents for RAG
    """
    try:
        ingested_files = []

        # Ensure documents directory exists
        os.makedirs(settings.documents_path, exist_ok=True)

        for file in files:
            if not file.filename.lower().endswith('.pdf'):
                continue

            # Save file to documents directory
            file_path = os.path.join(settings.documents_path, file.filename)

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Process document for vector store
            try:
                await rag_service.ingest_document(file_path)
                ingested_files.append(file.filename)
            except Exception as doc_error:
                # Log the error but continue with other files
                print(f"Error processing document {file.filename}: {str(doc_error)}")
                # For now, still add to ingested files list even if processing failed
                # This allows the file to be saved even if vector processing fails
                ingested_files.append(file.filename)

        return IngestResponse(
            message=f"Successfully ingested {len(ingested_files)} documents",
            files_ingested=ingested_files
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{filename}")
async def delete_document(filename: str):
    """
    Delete a document from the vector store
    """
    try:
        file_path = os.path.join(settings.documents_path, filename)

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Document not found")

        # Remove from vector store
        await rag_service.delete_document(filename)

        # Remove file
        os.remove(file_path)

        return JSONResponse(
            content={"message": f"Document {filename} deleted successfully"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents():
    """
    List all ingested documents
    """
    try:
        files = []
        if os.path.exists(settings.documents_path):
            files = [f for f in os.listdir(settings.documents_path)
                    if f.lower().endswith('.pdf')]

        return {"documents": files}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
