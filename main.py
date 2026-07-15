import logging
import os

from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from openai import OpenAIError
from sqlalchemy.exc import SQLAlchemyError

from app.agent import get_answer, get_answer_stream, get_embeddings
from app.knowledge_base import load_document, split_text, create_vector_db
from app.database import SessionLocal, init_db
from app.models import User, Conversation
from app.crud import (
    create_conversation,
    get_conversation,
    bump_conversation_count,
    save_message,
    save_document,
    get_user_by_username,
    create_user,
    seed_admin,
    get_chat_history,
    get_user_conversations,
    get_documents,
    delete_document,
    get_dashboard_stats,
)
from app.security import hash_password, verify_password, create_access_token
from app.auth import get_current_user, require_admin

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("rag-api")

app = FastAPI()


# ============================================================
# 全局异常处理
# ============================================================

@app.exception_handler(OpenAIError)
async def openai_exception_handler(request: Request, exc: OpenAIError):
    logger.error(f"LLM 调用失败: {exc}")
    return JSONResponse(
        status_code=502,
        content={
            "error": "LLM 服务异常",
            "detail": str(exc),
            "type": "llm_error",
        },
    )


@app.exception_handler(SQLAlchemyError)
async def db_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"数据库异常: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "数据库异常",
            "detail": str(exc),
            "type": "database_error",
        },
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    logger.warning(f"参数校验失败: {exc}")
    return JSONResponse(
        status_code=400,
        content={
            "error": "请求参数错误",
            "detail": str(exc),
            "type": "validation_error",
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTP 异常 {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "请求错误",
            "detail": exc.detail,
            "type": "http_error",
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"未捕获异常: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "服务器内部错误",
            "detail": str(exc),
            "type": "internal_error",
        },
    )


# ============================================================
# 启动事件
# ============================================================

@app.on_event("startup")
def startup():
    """启动时自动建表 + 初始化管理员（数据库不可用时只警告，不崩溃）"""
    try:
        init_db()
        logger.info("数据库表检查完成")
    except Exception as e:
        logger.warning(f"数据库初始化失败（服务仍可启动，首次 DB 操作时将报错）: {e}")

    try:
        db = SessionLocal()
        try:
            seed_admin(db)
            logger.info("Default admin account ensured. "
                        "Change the default password before production deployment.")
        finally:
            db.close()
    except Exception as e:
        logger.warning(f"管理员初始化失败（服务仍可启动）: {e}")

    logger.info("RAG API 启动完成")


class AskItem(BaseModel):
    question: str
    conversation_id: int | None = None  # None = 新建会话
    temperature: float | None = None    # 0~2，不传使用默认值
    top_p: float | None = None          # 0~1，不传使用默认值
    max_tokens: int | None = None       # 正整数，不传使用默认值
    model: str | None = None            # 模型名，不传使用 .env 默认值


class LoginItem(BaseModel):
    username: str
    password: str


class RegisterItem(BaseModel):
    username: str
    password: str
    display_name: str
    role: str = "employee"
    department: str | None = None


# ============================================================
# 认证接口
# ============================================================

@app.post("/login")
def login(item: LoginItem):
    """用户登录，返回 JWT"""
    db = SessionLocal()
    try:
        user = get_user_by_username(db, item.username)
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        if not verify_password(item.password, user.password_hash):
            raise HTTPException(status_code=401, detail="用户名或密码错误")

        token = create_access_token(user.id, user.role)
        logger.info(f"用户登录: {user.username} (role={user.role})")
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "display_name": user.display_name,
                "role": user.role,
            },
        }
    finally:
        db.close()


@app.post("/register")
def register(item: RegisterItem, current_user: User = Depends(require_admin)):
    """管理员创建新用户"""
    db = SessionLocal()
    try:
        existing = get_user_by_username(db, item.username)
        if existing:
            raise HTTPException(status_code=400, detail="用户名已存在")
        user = create_user(
            db,
            username=item.username,
            password_hash=hash_password(item.password),
            display_name=item.display_name,
            role=item.role,
            department=item.department,
        )
        logger.info(f"管理员 {current_user.username} 创建用户: {item.username} (role={item.role})")
        return {"id": user.id, "username": user.username, "display_name": user.display_name, "role": user.role}
    finally:
        db.close()


@app.get("/me")
def me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "display_name": current_user.display_name,
        "role": current_user.role,
        "department": current_user.department,
        "email": current_user.email,
    }


# ============================================================
# 业务接口
# ============================================================

# 问答接口（需登录）
@app.post("/chat")
def chat(item: AskItem, current_user: User = Depends(get_current_user)):
    # ── 参数范围校验 ──
    if item.temperature is not None and not (0 <= item.temperature <= 2):
        raise HTTPException(status_code=400, detail="temperature 必须在 0~2 之间")
    if item.top_p is not None and not (0 <= item.top_p <= 1):
        raise HTTPException(status_code=400, detail="top_p 必须在 0~1 之间")
    if item.max_tokens is not None and item.max_tokens <= 0:
        raise HTTPException(status_code=400, detail="max_tokens 必须为正整数")

    db = SessionLocal()
    try:
        # 会话：复用已有 或 新建
        if item.conversation_id:
            conv = get_conversation(db, item.conversation_id)
            if not conv:
                raise HTTPException(status_code=404, detail="会话不存在")
            if conv.user_id != current_user.id:
                raise HTTPException(status_code=403, detail="无权访问此会话")
        else:
            conv = create_conversation(db, current_user.id)

        # 加载历史消息（多轮对话上下文）
        history = []
        if item.conversation_id:
            past = get_chat_history(db, item.conversation_id, limit=20)
            history = [{"role": m.role, "content": m.content} for m in past]

        # 保存用户问题
        save_message(db, conv.id, current_user.id, "user", item.question)
        bump_conversation_count(db, conv)

        # 调用 Agent（带历史上下文 + LLM 动态参数）
        reply = get_answer(
            item.question,
            history=history,
            temperature=item.temperature,
            top_p=item.top_p,
            max_tokens=item.max_tokens,
            model=item.model,
        )

        # 保存 assistant 回复
        save_message(db, conv.id, current_user.id, "assistant", reply)
        bump_conversation_count(db, conv)

        return {"reply": reply, "conversation_id": conv.id}
    finally:
        db.close()


# 流式问答接口（需登录）
@app.post("/chat/stream")
async def chat_stream(item: AskItem, current_user: User = Depends(get_current_user)):
    """流式问答 — SSE 逐 token 推送"""
    # ── 参数范围校验 ──
    if item.temperature is not None and not (0 <= item.temperature <= 2):
        raise HTTPException(status_code=400, detail="temperature 必须在 0~2 之间")
    if item.top_p is not None and not (0 <= item.top_p <= 1):
        raise HTTPException(status_code=400, detail="top_p 必须在 0~1 之间")
    if item.max_tokens is not None and item.max_tokens <= 0:
        raise HTTPException(status_code=400, detail="max_tokens 必须为正整数")

    # ── 会话管理（同步部分） ──
    db = SessionLocal()
    try:
        if item.conversation_id:
            conv = get_conversation(db, item.conversation_id)
            if not conv:
                raise HTTPException(status_code=404, detail="会话不存在")
            if conv.user_id != current_user.id:
                raise HTTPException(status_code=403, detail="无权访问此会话")
        else:
            conv = create_conversation(db, current_user.id)

        history = []
        if item.conversation_id:
            past = get_chat_history(db, item.conversation_id, limit=20)
            history = [{"role": m.role, "content": m.content} for m in past]

        save_message(db, conv.id, current_user.id, "user", item.question)
        bump_conversation_count(db, conv)

        conv_id = conv.id
    finally:
        db.close()

    # ── SSE 生成器 ──
    async def event_stream():
        full_text = ""
        async for sse_line in get_answer_stream(
            item.question,
            history=history,
            temperature=item.temperature,
            top_p=item.top_p,
            max_tokens=item.max_tokens,
            model=item.model,
        ):
            # 捕获最终文本用于持久化
            if '"type": "done"' in sse_line:
                import json
                try:
                    data = json.loads(sse_line[6:])  # strip "data: "
                    full_text = data.get("full_text", "")
                except Exception:
                    pass

            yield f"{sse_line}\n\n"

        # 流结束后持久化 assistant 回复
        if full_text:
            db2 = SessionLocal()
            try:
                save_message(db2, conv_id, current_user.id, "assistant", full_text)
                c = get_conversation(db2, conv_id)
                if c:
                    bump_conversation_count(db2, c)
            except Exception:
                pass
            finally:
                db2.close()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# 会话列表（需登录）
@app.get("/conversations")
def list_conversations(current_user: User = Depends(get_current_user)):
    """获取当前用户的会话列表"""
    db = SessionLocal()
    try:
        convs = get_user_conversations(db, current_user.id)
        return [
            {
                "id": c.id,
                "title": c.title or "新的对话",
                "message_count": c.message_count or 0,
                "created_at": c.created_at.isoformat() if c.created_at else None,
                "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in convs
        ]
    finally:
        db.close()


# 会话消息记录（需登录）
@app.get("/conversations/{conversation_id}/messages")
def get_conversation_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
):
    """获取指定会话的消息记录"""
    db = SessionLocal()
    try:
        conv = get_conversation(db, conversation_id)
        if not conv:
            raise HTTPException(status_code=404, detail="会话不存在")
        if conv.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权访问此会话")

        messages = get_chat_history(db, conversation_id, limit=100)
        return [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "tool_name": m.tool_name,
                "token_count": m.token_count,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ]
    finally:
        db.close()


# 上传文件构建向量库（仅管理员）
@app.post("/upload")
async def upload(
    file: UploadFile = File(...),
    current_user: User = Depends(require_admin),
):
    logger.info(f"管理员 {current_user.username} 上传文件: {file.filename}")

    # 保存文件
    os.makedirs("data", exist_ok=True)
    save_path = os.path.join("data", file.filename)
    content = await file.read()
    file_size = len(content)
    with open(save_path, "wb") as f:
        f.write(content)

    # 获取文件类型
    ext = os.path.splitext(file.filename)[1].lower().lstrip(".")
    file_type = ext if ext in ("pdf", "docx", "txt") else "unknown"

    # 解析 & 切分 & 向量化
    docs = load_document(save_path)
    chunks = split_text(docs)
    create_vector_db(chunks, get_embeddings())

    # 写入 documents 表
    db = SessionLocal()
    try:
        doc = save_document(
            db,
            filename=file.filename,
            file_type=file_type,
            file_size=file_size,
            file_path=save_path,
            chunk_count=len(chunks),
            status="completed",
            uploaded_by=current_user.id,
        )
        logger.info(
            f"文档入库: id={doc.id} filename={file.filename} "
            f"type={file_type} chunks={len(chunks)} uploaded_by={current_user.id}"
        )
    finally:
        db.close()

    return {
        "msg": "文档导入完成，可以开始提问",
        "document_id": doc.id,
        "filename": file.filename,
        "chunk_count": len(chunks),
    }


# 文档列表（需登录，支持搜索）
@app.get("/documents")
def list_documents(
    keyword: str = "",
    current_user: User = Depends(get_current_user),
):
    """获取文档列表，可选文件名搜索"""
    db = SessionLocal()
    try:
        docs = get_documents(db, keyword=keyword if keyword else None)
        return [
            {
                "id": d.id,
                "filename": d.filename,
                "file_type": d.file_type,
                "file_size": d.file_size,
                "chunk_count": d.chunk_count,
                "status": d.status,
                "uploaded_by": d.uploaded_by,
                "created_at": d.created_at.isoformat() if d.created_at else None,
            }
            for d in docs
        ]
    finally:
        db.close()


# 删除文档（仅管理员）
@app.delete("/documents/{document_id}")
def remove_document(
    document_id: int,
    current_user: User = Depends(require_admin),
):
    """软删除文档（仅管理员）"""
    db = SessionLocal()
    try:
        ok = delete_document(db, document_id)
        if not ok:
            raise HTTPException(status_code=404, detail="文档不存在")
        return {"msg": "文档已删除"}
    finally:
        db.close()


# Dashboard 统计（需登录）
@app.get("/dashboard/stats")
def dashboard(current_user: User = Depends(get_current_user)):
    """获取 Dashboard 统计数据"""
    db = SessionLocal()
    try:
        return get_dashboard_stats(db)
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)