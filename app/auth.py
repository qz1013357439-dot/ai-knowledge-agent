"""认证模块 — JWT 依赖注入 + 登录 / 当前用户接口"""

import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.database import SessionLocal
from app.models import User
from app.security import decode_access_token, verify_password, create_access_token
from app.crud import get_user_by_id, get_user_by_username

logger = logging.getLogger("rag-api.auth")
security_scheme = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)) -> User:
    """从 JWT 解析当前用户（FastAPI 依赖注入）"""
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except Exception as e:
        # ---- 临时调试日志 ----
        import jwt as _jwt
        exc_type = type(e).__name__
        try:
            unverified = _jwt.decode(token, options={"verify_signature": False})
            exp_ts = unverified.get("exp")
            if exp_ts:
                from datetime import datetime, timezone
                exp_dt = datetime.fromtimestamp(exp_ts, tz=timezone.utc)
                now_dt = datetime.now(timezone.utc)
                logger.warning(
                    f"[AUTH] JWT rejected — exception={exc_type}, "
                    f"exp={exp_dt.isoformat()}, server_utc={now_dt.isoformat()}"
                )
            else:
                logger.warning(f"[AUTH] JWT rejected — exception={exc_type}, no exp claim")
        except Exception:
            logger.warning(f"[AUTH] JWT rejected — exception={exc_type}, cannot decode payload")
        # ---- 临时调试日志结束 ----
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="令牌无效或已过期")

    db = SessionLocal()
    try:
        user = get_user_by_id(db, user_id)
        if not user or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在或已禁用")
        return user
    finally:
        db.close()


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """要求管理员角色"""
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="仅管理员可执行此操作")
    return current_user
