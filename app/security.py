"""安全模块 — 密码哈希 + JWT 令牌"""

import logging
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt

from app.config import JWT_SECRET_KEY

logger = logging.getLogger("rag-api.jwt")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24


# ============================================================
# Password
# ============================================================

def hash_password(password: str) -> str:
    """明文 → bcrypt 哈希"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed: str) -> bool:
    """验证明文密码是否匹配哈希"""
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed.encode("utf-8"))


# ============================================================
# JWT
# ============================================================

def create_access_token(user_id: int, role: str, expires_hours: int = ACCESS_TOKEN_EXPIRE_HOURS) -> str:
    """生成 JWT access token"""
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=expires_hours),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    """解析 JWT，返回 payload；无效则抛出异常"""

    # ---- 临时调试日志 ----
    try:
        unverified = jwt.decode(token, options={"verify_signature": False})
        exp_ts = unverified.get("exp")
        if exp_ts:
            exp_dt = datetime.fromtimestamp(exp_ts, tz=timezone.utc)
            now_dt = datetime.now(timezone.utc)
            remaining = (exp_dt - now_dt).total_seconds()
            logger.debug(
                f"[JWT] token exp={exp_dt.isoformat()} "
                f"server_utc={now_dt.isoformat()} "
                f"remaining={remaining:.1f}s"
            )
    except Exception:
        pass  # 无法解析不验证签名的情况，静默跳过
    # ---- 临时调试日志结束 ----

    return jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
