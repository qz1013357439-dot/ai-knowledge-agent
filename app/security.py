"""安全模块 — 密码哈希 + JWT 令牌"""

from datetime import datetime, timedelta, timezone
import bcrypt
import jwt

from app.config import JWT_SECRET_KEY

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
    return jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
