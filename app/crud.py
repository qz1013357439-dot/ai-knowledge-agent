"""数据库 CRUD 操作 — users / conversations / chat_history / documents"""

from datetime import datetime
from app.database import SessionLocal
from app.models import User, Conversation, ChatHistory, Document


# ============================================================
# User
# ============================================================

def create_user(
    db,
    username: str,
    password_hash: str,
    display_name: str,
    role: str = "employee",
    email: str | None = None,
    department: str | None = None,
) -> User:
    """创建新用户"""
    user = User(
        username=username,
        password_hash=password_hash,
        display_name=display_name,
        email=email,
        role=role,
        department=department,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_username(db, username: str) -> User | None:
    """按用户名查询"""
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db, user_id: int) -> User | None:
    """按 ID 查询"""
    return db.query(User).filter(User.id == user_id).first()


def seed_admin(db):
    """初始化默认管理员账号（不存在则创建）"""
    from app.security import hash_password
    admin = get_user_by_username(db, "admin")
    if not admin:
        admin = create_user(
            db,
            username="admin",
            password_hash=hash_password("admin123"),
            display_name="系统管理员",
            role="admin",
        )
    return admin


def get_or_create_default_user(db):
    """获取默认用户，不存在则创建（已弃用，保留向后兼容）"""
    user = db.query(User).filter(User.username == "default").first()
    if not user:
        user = User(
            username="default",
            password_hash="",
            display_name="默认用户",
            role="employee",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


# ============================================================
# Conversation
# ============================================================

def create_conversation(db, user_id: int, title: str | None = None) -> Conversation:
    """创建新会话"""
    conv = Conversation(
        user_id=user_id,
        title=title[:200] if title else None,
        message_count=0,
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def get_conversation(db, conversation_id: int) -> Conversation | None:
    """按 ID 查询会话"""
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()


def get_user_conversations(db, user_id: int, limit: int = 50) -> list[Conversation]:
    """获取用户最近的 N 个会话（按更新时间倒序）"""
    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .filter(Conversation.deleted_at.is_(None))
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
        .all()
    )


def bump_conversation_count(db, conv: Conversation):
    """会话消息数 +1，更新活跃时间"""
    conv.message_count = (conv.message_count or 0) + 1
    conv.updated_at = datetime.utcnow()
    # 首条消息自动设为标题
    if conv.title is None and conv.message_count == 1:
        first_msg = (
            db.query(ChatHistory)
            .filter(ChatHistory.conversation_id == conv.id)
            .order_by(ChatHistory.created_at)
            .first()
        )
        if first_msg:
            conv.title = first_msg.content[:200]
    db.commit()


# ============================================================
# ChatHistory
# ============================================================

def save_message(
    db,
    conversation_id: int,
    user_id: int,
    role: str,
    content: str,
    tool_name: str | None = None,
    tool_result: str | None = None,
    token_count: int | None = None,
    retrieved_docs: list | None = None,
) -> ChatHistory:
    """保存一条聊天消息"""
    msg = ChatHistory(
        conversation_id=conversation_id,
        user_id=user_id,
        role=role,
        content=content,
        tool_name=tool_name,
        tool_result=tool_result,
        token_count=token_count,
        retrieved_docs=retrieved_docs,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def get_chat_history(db, conversation_id: int, limit: int = 20) -> list[ChatHistory]:
    """获取会话最近的 N 条消息"""
    return (
        db.query(ChatHistory)
        .filter(ChatHistory.conversation_id == conversation_id)
        .order_by(ChatHistory.created_at.desc())
        .limit(limit)
        .all()[::-1]  # 反转回时间正序
    )


# ============================================================
# Document
# ============================================================

def save_document(
    db,
    filename: str,
    file_type: str,
    file_size: int,
    file_path: str,
    chunk_count: int,
    status: str = "completed",
    uploaded_by: int | None = None,
) -> Document:
    """保存文档上传记录"""
    doc = Document(
        filename=filename,
        file_type=file_type,
        file_size=file_size,
        file_path=file_path,
        chunk_count=chunk_count,
        status=status,
        uploaded_by=uploaded_by,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def get_documents(db, keyword: str | None = None, limit: int = 50) -> list[Document]:
    """文档列表，支持按文件名搜索"""
    q = db.query(Document).filter(Document.deleted_at.is_(None))
    if keyword:
        q = q.filter(Document.filename.ilike(f"%{keyword}%"))
    return q.order_by(Document.created_at.desc()).limit(limit).all()


def delete_document(db, doc_id: int) -> bool:
    """软删除文档"""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        return False
    doc.deleted_at = datetime.utcnow()
    db.commit()
    return True


def get_dashboard_stats(db):
    """Dashboard 统计数据"""
    from sqlalchemy import func as _func
    return {
        "user_count": db.query(_func.count(User.id)).filter(User.deleted_at.is_(None)).scalar() or 0,
        "document_count": db.query(_func.count(Document.id)).filter(Document.deleted_at.is_(None)).scalar() or 0,
        "conversation_count": db.query(_func.count(Conversation.id)).filter(Conversation.deleted_at.is_(None)).scalar() or 0,
        "chat_count": db.query(_func.count(ChatHistory.id)).scalar() or 0,
        "recent_documents": [
            {"id": d.id, "filename": d.filename, "file_type": d.file_type, "status": d.status, "created_at": d.created_at.isoformat() if d.created_at else None}
            for d in db.query(Document).filter(Document.deleted_at.is_(None)).order_by(Document.created_at.desc()).limit(5).all()
        ],
        "recent_conversations": [
            {"id": c.id, "title": c.title or "新的对话", "message_count": c.message_count or 0, "updated_at": c.updated_at.isoformat() if c.updated_at else None}
            for c in db.query(Conversation).filter(Conversation.deleted_at.is_(None)).order_by(Conversation.updated_at.desc()).limit(5).all()
        ],
    }
