from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import List
import os
import shutil
from pathlib import Path

from config import settings
from services.rag_service import rag_service
from services.file_parser import file_parser_service

router = APIRouter()

UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


def validate_file(file: UploadFile) -> bool:
    """Validate uploaded file"""
    # Check extension
    ext = Path(file.filename).suffix.lower()
    if ext not in file_parser_service.supported_extensions():
        return False

    return True


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document"""
    if not validate_file(file):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {file_parser_service.supported_extensions()}"
        )

    try:
        # Save file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Add to RAG
        result = await rag_service.add_document(
            str(file_path),
            metadata={"original_filename": file.filename}
        )

        return JSONResponse({
            "message": "Document uploaded successfully",
            "filename": file.filename,
            "chunks_added": result["chunks_added"]
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = await rag_service.list_documents()
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete/{filename}")
async def delete_document(filename: str):
    """Delete a document"""
    try:
        deleted = await rag_service.delete_document(filename)

        # Also delete from uploads folder
        file_path = UPLOAD_DIR / filename
        if file_path.exists():
            file_path.unlink()

        return {"message": f"Deleted {deleted} chunks from {filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_documents(query: str, n_results: int = 5):
    """Search documents"""
    try:
        results = await rag_service.search(query, n_results=n_results)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
