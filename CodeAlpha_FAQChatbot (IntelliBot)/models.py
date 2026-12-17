"""SQLAlchemy database models for IntelliBot."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utcnow() -> datetime:
    """Return timezone-naive UTC datetime for SQLite compatibility."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class AdminUser(db.Model):
    """Administrator account for protected dashboard access."""

    __tablename__ = "admin_users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False, default="System Administrator")
    role = db.Column(db.String(50), nullable=False, default="Administrator")
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    last_login_at = db.Column(db.DateTime, nullable=True)

    @property
    def initials(self) -> str:
        parts = [p for p in (self.full_name or self.username).split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return (parts[0][:2] if parts else "AD").upper()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role,
            "initials": self.initials,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
        }


class Category(db.Model):
    """Category for organizing FAQs and Knowledge Base documents."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(96), unique=True, nullable=False, index=True)
    description = db.Column(db.String(255), default="", nullable=False)
    color = db.Column(db.String(20), default="#087F5B", nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    faqs = db.relationship("FAQ", back_populates="category", lazy="dynamic")
    knowledge_docs = db.relationship("KnowledgeDocument", back_populates="category", lazy="dynamic")

    def to_dict(self, include_counts: bool = True) -> dict:
        data = {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "color": self.color,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_counts:
            data["faq_count"] = self.faqs.count()
            data["knowledge_count"] = self.knowledge_docs.count()
        return data


class FAQ(db.Model):
    """FAQ entry stored in SQLite for fast matching."""

    __tablename__ = "faqs"

    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.String(500), default="", nullable=False)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True
    )
    is_active = db.Column(db.Boolean, default=True, nullable=False, index=True)
    hit_count = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    category = db.relationship("Category", back_populates="faqs")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "question": self.question,
            "answer": self.answer,
            "keywords": self.keywords,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "Uncategorized",
            "category_color": self.category.color if self.category else "#71817C",
            "is_active": self.is_active,
            "hit_count": self.hit_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class KnowledgeDocument(db.Model):
    """Uploaded or manually authored knowledge document for grounded AI answers."""

    __tablename__ = "knowledge_documents"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True
    )
    source_type = db.Column(db.String(20), nullable=False, default="manual")  # manual, txt, pdf, docx
    original_filename = db.Column(db.String(255), nullable=True)
    stored_filename = db.Column(db.String(255), nullable=True)
    file_size = db.Column(db.Integer, default=0, nullable=False)
    content = db.Column(db.Text, nullable=False)
    chunk_count = db.Column(db.Integer, default=1, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    category = db.relationship("Category", back_populates="knowledge_docs")

    def to_dict(self, include_content: bool = True) -> dict:
        excerpt = (self.content[:220] + "...") if len(self.content or "") > 220 else (self.content or "")
        data = {
            "id": self.id,
            "title": self.title,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "General",
            "category_color": self.category.color if self.category else "#0F766E",
            "source_type": self.source_type,
            "original_filename": self.original_filename,
            "file_size": self.file_size,
            "chunk_count": self.chunk_count,
            "char_count": len(self.content or ""),
            "excerpt": excerpt,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_content:
            data["content"] = self.content
        return data


class Conversation(db.Model):
    """Chat conversation session."""

    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True)
    session_uid = db.Column(
        db.String(32),
        unique=True,
        nullable=False,
        index=True,
        default=lambda: f"CONV-{uuid.uuid4().hex[:8].upper()}",
    )
    title = db.Column(db.String(160), nullable=False, default="New Conversation")
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False, index=True)

    messages = db.relationship(
        "Message",
        back_populates="conversation",
        order_by="Message.created_at.asc(), Message.id.asc()",
        cascade="all, delete-orphan",
    )

    def to_dict(self, include_messages: bool = False) -> dict:
        msgs = list(self.messages)
        user_msgs = [m for m in msgs if m.role == "user"]
        assistant_msgs = [m for m in msgs if m.role == "assistant"]
        answered_count = sum(1 for m in assistant_msgs if m.is_answered)
        unanswered_count = sum(1 for m in assistant_msgs if not m.is_answered)
        sources = sorted({m.source for m in assistant_msgs if m.source})
        last_user = user_msgs[-1].content if user_msgs else ""
        last_assistant = assistant_msgs[-1] if assistant_msgs else None

        data = {
            "id": self.id,
            "session_uid": self.session_uid,
            "title": self.title,
            "message_count": len(msgs),
            "question_count": len(user_msgs),
            "answered_count": answered_count,
            "unanswered_count": unanswered_count,
            "has_unanswered": unanswered_count > 0,
            "sources": sources,
            "last_question": last_user,
            "last_source": last_assistant.source if last_assistant else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_messages:
            data["messages"] = [m.to_dict() for m in msgs]
        return data


class Message(db.Model):
    """Individual user or assistant message in a conversation."""

    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(
        db.Integer, db.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role = db.Column(db.String(20), nullable=False)  # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    source = db.Column(
        db.String(32), nullable=False, default="user"
    )  # user, faq, knowledge_ai, gemini, knowledge_fallback, error
    source_detail = db.Column(db.String(255), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    matched_faq_id = db.Column(
        db.Integer, db.ForeignKey("faqs.id", ondelete="SET NULL"), nullable=True
    )
    is_answered = db.Column(db.Boolean, default=True, nullable=False, index=True)
    response_time_ms = db.Column(db.Integer, nullable=True)
    tokens_used = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)

    conversation = db.relationship("Conversation", back_populates="messages")
    feedbacks = db.relationship(
        "Feedback", back_populates="message", cascade="all, delete-orphan"
    )

    def to_dict(self) -> dict:
        latest_feedback = self.feedbacks[-1].rating if self.feedbacks else None
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "role": self.role,
            "content": self.content,
            "source": self.source,
            "source_detail": self.source_detail,
            "confidence": self.confidence,
            "matched_faq_id": self.matched_faq_id,
            "is_answered": self.is_answered,
            "response_time_ms": self.response_time_ms,
            "tokens_used": self.tokens_used,
            "feedback_rating": latest_feedback,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Feedback(db.Model):
    """User rating (helpful / not helpful) tied to a bot response."""

    __tablename__ = "feedbacks"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(
        db.Integer, db.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=True, index=True
    )
    message_id = db.Column(
        db.Integer, db.ForeignKey("messages.id", ondelete="CASCADE"), nullable=True, index=True
    )
    user_question = db.Column(db.Text, nullable=False, default="")
    bot_answer = db.Column(db.Text, nullable=False, default="")
    rating = db.Column(db.String(20), nullable=False, index=True)  # 'helpful' or 'not_helpful'
    comment = db.Column(db.String(500), nullable=False, default="")
    source = db.Column(db.String(32), nullable=False, default="gemini")
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)

    message = db.relationship("Message", back_populates="feedbacks")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "message_id": self.message_id,
            "user_question": self.user_question,
            "bot_answer": self.bot_answer,
            "rating": self.rating,
            "comment": self.comment,
            "source": self.source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class AppSetting(db.Model):
    """Key-value persistent application and chatbot settings."""

    __tablename__ = "app_settings"

    key = db.Column(db.String(80), primary_key=True)
    value = db.Column(db.Text, nullable=False, default="")
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)
