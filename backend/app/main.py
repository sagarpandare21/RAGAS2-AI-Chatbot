from backend.app.services.web_processor import process_website
import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from backend.app.services.document_processor import (
    process_document,
    split_text
)

from backend.app.services.vector_store import add_documents, list_documents, delete_document
from backend.app.services.rag_pipeline import answer_question

from backend.app.config import APP_NAME, APP_VERSION, UPLOAD_FOLDER


# Initialize FastAPI
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Create upload directory
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


class ChatRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "Welcome to RAGAS2 AI Chatbot",
        "status": "Running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    allowed_extensions = [".pdf", ".docx", ".txt"]

    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    filename = os.path.basename(file.filename)

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        text = process_document(file_path)

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in document."
            )

        chunks = split_text(text)

        total = add_documents(chunks, filename)

        return {
            "message": "Document uploaded successfully",
            "filename": filename,
            "total_chunks": total
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await file.close()


@app.post("/chat")
def chat(request: ChatRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    result = answer_question(request.question)

    return result

from hashlib import sha256

class WebsiteRequest(BaseModel):
    url: str


@app.post("/upload-website")
def upload_website(request: WebsiteRequest):
    try:
        url = request.url.strip()

        # Extract website content
        text = process_website(url)

        # Split website text into chunks
        chunks = split_text(text)

        # Create a unique source ID
        website_id = "website_" + sha256(
            url.encode()
        ).hexdigest()[:12]

        # Store website content in ChromaDB
        total = add_documents(chunks, website_id, source_name=url)

        return {
            "message": "Website uploaded successfully",
            "website": url,
            "total_chunks": total
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
@app.get("/documents")
def get_documents():
    return {
        "documents": list_documents()
    }


@app.delete("/documents/{document_name}")
def remove_document(document_name: str):
    deleted = delete_document(document_name)

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "message": "Document deleted successfully",
        "deleted_chunks": deleted
    }