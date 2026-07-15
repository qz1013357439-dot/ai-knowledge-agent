"""应用配置 — 所有配置从 .env 加载"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 项目根目录（app/config.py 的父目录）
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 显式加载项目根目录下的 .env 文件，不依赖 CWD
load_dotenv(PROJECT_ROOT / ".env")

# LLM 配置
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-3.5-turbo")

# JWT 配置
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-change-me")
