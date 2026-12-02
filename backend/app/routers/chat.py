
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.chat import ChatRequest, ChatResponse, SourceResponse
from app.services.rag_service import get_rag_response
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/chat", tags=["Legal AI Chat"])


DISCLAIMER = (
    "LegalLens provides general legal information and does not replace "
    "professional legal advice. AI-generated information may be incomplete "
    "or incorrect. Please consult a qualified legal professional for advice "
    "regarding your specific case."
)


def get_chat_session_id(request: Request) -> str:
    session_id = request.session.get("chat_session_id")

    if not session_id:
        raise HTTPException(
            status_code=401,
            detail="Chat session missing. Please log in again."
        )

    return session_id


@router.post("/", response_model=ChatResponse)
def chat_with_legal_lens(
    request: Request,
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session_id = get_chat_session_id(request)

    # Continue an existing conversation only if it belongs to
    # the current user and the current login session.
    if chat_request.conversation_id is not None:
        conversation = (
            db.query(Conversation)
            .filter(
                Conversation.id == chat_request.conversation_id,
                Conversation.user_id == current_user.id,
                Conversation.session_id == session_id,
                Conversation.is_active.is_(True)
            )
            .first()
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Active conversation not found."
            )

    else:
        # Create a new conversation for this login session.
        conversation = Conversation(
            user_id=current_user.id,
            session_id=session_id,
            title=chat_request.question[:200],
            is_active=True
        )

        db.add(conversation)
        db.flush()

    try:
        result = get_rag_response(chat_request.question)

        sources = [
            SourceResponse(
                file_name=document.metadata.get("file_name", "Unknown"),
                category=document.metadata.get("category", "General")
            )
            for document in result["documents"]
        ]

        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=chat_request.question
        )

        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=result["answer"],
            sources=[source.model_dump() for source in sources]
        )

        db.add_all([user_message, assistant_message])
        db.commit()

        return ChatResponse(
            conversation_id=conversation.id,
            answer=result["answer"],
            sources=sources,
            disclaimer=DISCLAIMER,
            consultation_suggested=True
        )

    except Exception:
        db.rollback()
        raise


@router.post("/end")
def end_chat(
    request: Request,
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session_id = get_chat_session_id(request)

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id,
            Conversation.session_id == session_id,
            Conversation.is_active.is_(True)
        )
        .first()
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Active conversation not found."
        )

    try:
        # Delete messages first, then the conversation.
        db.query(Message).filter(
            Message.conversation_id == conversation.id
        ).delete(synchronize_session=False)

        db.delete(conversation)
        db.commit()

        return {
            "message": "Chat ended and conversation deleted successfully.",
            "conversation_id": conversation_id
        }

    except Exception:
        db.rollback()
        raise

@router.get("/{conversation_id}")
def get_chat_history(
    conversation_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session_id = get_chat_session_id(request)

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id,
            Conversation.session_id == session_id,
            Conversation.is_active.is_(True)
        )
        .first()
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Active conversation not found."
        )

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.id.asc())
        .all()
    )

    return {
        "conversation_id": conversation.id,
        "title": conversation.title,
        "messages": [
            {
                "role": message.role,
                "content": message.content,
                "sources": message.sources or []
            }
            for message in messages
        ]
    }
