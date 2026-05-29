import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel

from backend.auth.dependencies import get_current_user, require_admin
from backend.models.user import User
from backend.services.analytics_service import analyze_reviews
from backend.services.csv_service import generate_csv_summary, process_csv
from backend.services.hallucination_guard import validate_response
from backend.services.image_service import process_image
from backend.services.pdf_service import process_pdf
from backend.services.rag_service import (
    add_documents_to_rag,
    add_documents_to_shared_rag,
    query_rag,
)

router = APIRouter(prefix="/ai", tags=["AI Features"])

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
CSV_EXTENSIONS = {".csv"}
CSV_MIME_TYPES = {"text/csv", "application/vnd.ms-excel"}
PDF_EXTENSIONS = {".pdf"}
PDF_MIME_TYPES = {"application/pdf"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}
IMAGE_MIME_TYPES = {"image/png", "image/jpeg", "image/jpg"}


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    reply: str
    conversation_id: str


def _validate_filename(file: UploadFile, allowed_extensions: set[str], label: str) -> None:
    filename = (file.filename or "").lower()
    if not filename or not any(filename.endswith(ext) for ext in allowed_extensions):
        raise HTTPException(status_code=400, detail=f"Only {label} files are allowed")


def _validate_content_type(file: UploadFile, allowed_types: set[str], label: str) -> None:
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"Invalid MIME type. Must be {label}.")


async def _read_upload_bytes(file: UploadFile) -> bytes:
    """
    We read once, validate once, and then pass plain bytes into the service layer.
    That keeps the route logic predictable and the parsing services easy to test.
    """
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="File is empty.")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 10MB.")
    return content


def _store_private_document(text: str, source: str, user_id: str) -> None:
    stored, message = add_documents_to_rag(text, source, user_id)
    if not stored:
        raise HTTPException(status_code=500, detail=message)


def _store_shared_document(text: str, source: str) -> None:
    stored, message = add_documents_to_shared_rag(text, source)
    if not stored:
        raise HTTPException(status_code=500, detail=message)


@router.post("/chat", response_model=ChatResponse, summary="Send a message to the AI (protected)")
def chat_with_ai(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        raw_reply = query_rag(request.message, str(current_user.id))
        safe_reply = validate_response(raw_reply, request.message)
        return ChatResponse(
            reply=safe_reply,
            conversation_id=request.conversation_id or str(uuid.uuid4()),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/upload/csv", summary="Upload CSV for review analysis")
async def upload_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    _validate_filename(file, CSV_EXTENSIONS, "CSV")
    _validate_content_type(file, CSV_MIME_TYPES, "CSV")
    content = await _read_upload_bytes(file)

    success, message, reviews = process_csv(content, file.filename or "uploaded.csv")
    if not success:
        raise HTTPException(status_code=400, detail=message)

    csv_text = generate_csv_summary(reviews)
    analysis = analyze_reviews(csv_text)
    _store_private_document(csv_text, file.filename or "uploaded.csv", str(current_user.id))

    return {
        "message": "CSV processed successfully",
        "analysis": analysis,
        "reviews_analyzed": len(reviews),
    }


@router.post("/upload/pdf", summary="Upload PDF for shared RAG")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(require_admin),
):
    _validate_filename(file, PDF_EXTENSIONS, "PDF")
    _validate_content_type(file, PDF_MIME_TYPES, "PDF")
    content = await _read_upload_bytes(file)

    success, message, text = process_pdf(content, file.filename or "uploaded.pdf")
    if not success:
        raise HTTPException(status_code=400, detail=message)

    # Admin PDFs now land in the shared namespace, which matches the product story
    # and keeps important business docs available across user sessions.
    _store_shared_document(text, file.filename or "uploaded.pdf")

    return {
        "message": "PDF processed successfully and added to the shared knowledge base.",
        "characters_indexed": len(text),
    }


@router.post("/upload/image", summary="Upload Image for analysis")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    _validate_filename(file, IMAGE_EXTENSIONS, "image")
    _validate_content_type(file, IMAGE_MIME_TYPES, "an image")
    content = await _read_upload_bytes(file)

    success, message, text = process_image(content, file.filename or "uploaded-image")
    if not success:
        raise HTTPException(status_code=400, detail=message)

    _store_private_document(text, file.filename or "uploaded-image", str(current_user.id))

    return {"message": "Image processed successfully", "extracted_text": text}


@router.get("/status", summary="Check AI service status")
def ai_status(current_user: User = Depends(get_current_user)):
    return {
        "status": "ready",
        "user": current_user.username,
        "message": "AI service is running with private and shared RAG capabilities.",
    }
