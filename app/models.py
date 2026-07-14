"""ORM 模型 — users / conversations / chat_history / documents"""

from datetime import datetime
from sqlalchemy import (
    Column, BigInteger, Integer, String, Text, DateTime,
    JSON, ForeignKey, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id            = Column(BigInteger, primary_key=True, autoincrement=True)
    username      = Column(String(50), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    display_name  = Column(String(100), nullable=False)
    email         = Column(String(255), nullable=True, unique=True)
    role          = Column(String(20), nullable=False, default="employee")
    department    = Column(String(128), nullable=True)
    is_active     = Column(Integer, nullable=False, default=1)
    last_login_at = Column(DateTime, nullable=True)
    created_at    = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at    = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at    = Column(DateTime, nullable=True)

    # 关系
    conversations = relationship("Conversation", back_populates="user")
    chat_messages = relationship("ChatHistory", back_populates="user")
    documents     = relationship("Document", back_populates="uploader")


class Conversation(Base):
    __tablename__ = "conversations"

    id            = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id       = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    title         = Column(String(200), nullable=True)
    message_count = Column(Integer, nullable=False, default=0)
    created_at    = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at    = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at    = Column(DateTime, nullable=True)

    # 关系
    user     = relationship("User", back_populates="conversations")
    messages = relationship("ChatHistory", back_populates="conversation", order_by="ChatHistory.created_at")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id              = Column(BigInteger, primary_key=True, autoincrement=True)
    conversation_id = Column(BigInteger, ForeignKey("conversations.id"), nullable=False)
    user_id         = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    role            = Column(String(20), nullable=False)
    content         = Column(Text, nullable=False)
    tool_name       = Column(String(100), nullable=True)
    tool_result     = Column(Text, nullable=True)
    token_count     = Column(Integer, nullable=True)
    retrieved_docs  = Column(JSON, nullable=True)
    created_at      = Column(DateTime, nullable=False, default=datetime.utcnow)

    # 关系
    conversation = relationship("Conversation", back_populates="messages")
    user         = relationship("User", back_populates="chat_messages")


class Document(Base):
    __tablename__ = "documents"

    id            = Column(BigInteger, primary_key=True, autoincrement=True)
    filename      = Column(String(500), nullable=False)
    file_type     = Column(String(20), nullable=False)
    file_size     = Column(BigInteger, nullable=True)
    file_path     = Column(String(1000), nullable=True)
    file_hash     = Column(String(64), nullable=True, unique=True)
    chunk_count   = Column(Integer, nullable=True)
    status        = Column(String(30), nullable=False, default="uploading")
    error_message = Column(Text, nullable=True)
    uploaded_by   = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    created_at    = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at    = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at    = Column(DateTime, nullable=True)

    # 关系
    uploader = relationship("User", back_populates="documents")
