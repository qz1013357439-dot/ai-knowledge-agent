# Enterprise RAG Agent

企业知识库智能问答系统 — 基于 RAG + LangGraph Agent，支持文档上传、向量检索、多轮对话，带 JWT 鉴权与 MySQL 持久化。

## 功能

- **文档解析**：支持 PDF / DOCX / TXT 上传，自动解析与文本切分
- **向量检索**：BGE-small-zh-v1.5 本地 Embedding + FAISS 向量库
- **智能问答**：LangGraph ReAct Agent，基于 DeepSeek V4 自主判断是否检索知识库
- **JWT 鉴权**：Admin / Employee 角色权限，/upload 仅管理员可访问
- **数据持久化**：MySQL 存储用户、会话、聊天记录、文档元数据
- **异常处理**：全局异常中间件，LLM / DB / 参数校验异常统一 JSON 响应
- **延迟加载**：无 API Key 也能启动服务，/upload 不受 LLM 影响

## 技术栈

| 层级 | 技术 |
|---|---|
| API 框架 | FastAPI + Uvicorn |
| Agent | LangGraph (`create_react_agent`) |
| LLM | DeepSeek V4 Pro（兼容 OpenAI SDK） |
| Embedding | BAAI/bge-small-zh-v1.5（HuggingFace） |
| 向量库 | FAISS |
| 关系数据库 | MySQL 5.7+ / SQLAlchemy ORM |
| 鉴权 | JWT（PyJWT + bcrypt） |
| 文档解析 | PyPDF / python-docx / docx2txt |
| 配置管理 | python-dotenv |

## 目录结构

```
ai-knowledge-agent/
├── main.py                    # FastAPI 入口（路由 / 异常处理 / 启动）
├── app/
│   ├── agent.py               # LangGraph ReAct Agent（延迟初始化）
│   ├── knowledge_base.py      # 文档加载 / 切分 / FAISS 向量库
│   ├── auth.py                # JWT 依赖注入（get_current_user / require_admin）
│   ├── security.py            # bcrypt 密码 / JWT 签发与验证
│   ├── config.py              # 配置加载（dotenv）
│   ├── database.py            # SQLAlchemy 引擎 + 连接池
│   ├── models.py              # ORM 模型（User / Conversation / ChatHistory / Document）
│   └── crud.py                # 数据库 CRUD 操作
├── sql/
│   └── init.sql               # MySQL 建表 DDL
├── tests/
│   └── Dockerfile              # Docker 部署（待完善）
├── .env.example               # 环境变量模板
├── .gitignore
└── requirements.txt
```

## 环境安装

```bash
# 1. 克隆项目
git clone https://github.com/qz1013357439-dot/ai-knowledge-agent.git
cd ai-knowledge-agent

# 2. 创建虚拟环境
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # macOS / Linux

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 API Key 和数据库连接信息

# 5. 创建数据库
# 在 MySQL 中执行：
#   CREATE DATABASE enterprise_rag DEFAULT CHARACTER SET utf8mb4;
# 或直接导入建表脚本：
#   mysql -u root -p enterprise_rag < sql/init.sql

# 6. 启动服务
python main.py
```

## .env.example

```env
# LLM 配置
OPENAI_API_KEY=your-api-key-here
OPENAI_BASE_URL=https://api.deepseek.com
MODEL_NAME=deepseek-v4-pro

# MySQL 配置
DATABASE_URL=mysql+pymysql://user:password@127.0.0.1:3306/enterprise_rag?charset=utf8mb4

# JWT 密钥（生产环境请使用随机字符串）
JWT_SECRET_KEY=your-random-secret-key
```

> **注意**：生产部署时务必修改 JWT 密钥和管理员默认密码。

## 启动

```bash
python main.py
# 服务运行在 http://127.0.0.1:8000
# Swagger 文档：http://127.0.0.1:8000/docs
```

启动后自动创建数据库表，并初始化默认管理员账号。

## API 接口

### 认证

| 方法 | 路径 | 鉴权 | 说明 |
|---|---|---|---|
| POST | `/login` | 无 | 用户名 + 密码登录，返回 JWT |
| POST | `/register` | Admin | 管理员创建新用户 |
| GET | `/me` | JWT | 获取当前用户信息 |

### 业务

| 方法 | 路径 | 鉴权 | 说明 |
|---|---|---|---|
| POST | `/chat` | JWT | 知识库问答（支持 `conversation_id` 延续对话） |
| POST | `/upload` | Admin | 上传文档（PDF / DOCX / TXT），自动解析入库 |

### 权限矩阵

| 接口 | 未登录 | Employee | Admin |
|---|---|---|---|
| `POST /login` | ✅ | ✅ | ✅ |
| `POST /register` | ❌ | ❌ | ✅ |
| `GET /me` | ❌ | ✅ | ✅ |
| `POST /chat` | ❌ | ✅ | ✅ |
| `POST /upload` | ❌ | ❌ | ✅ |

### 调用示例

```bash
# 1. 登录
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"your-password"}'

# 2. 上传文档（管理员）
curl -X POST http://127.0.0.1:8000/upload \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@知识库文档.pdf"

# 3. 提问
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"question":"什么是RAG？"}'

# 4. 延续对话
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"question":"能详细解释一下吗？","conversation_id":1}'
```

## 数据库

### 表结构

| 表 | 说明 |
|---|---|
| `users` | 用户表（username / password_hash / role / department / 软删除） |
| `conversations` | 对话会话表（user_id / title / message_count / 软删除） |
| `chat_history` | 聊天消息表（role: user\|assistant\|tool / content / token_count / retrieved_docs） |
| `documents` | 文档表（filename / file_type / chunk_count / status / file_hash 去重） |

### 索引与外键

- `users.username` / `users.email` — UNIQUE
- `documents.file_hash` — UNIQUE（防止重复上传）
- `chat_history` → `conversations` — CASCADE 删除
- 所有业务查询字段均建索引

## 项目亮点

- **工程化分层**：API / Agent / RAG / Data / Config 五层解耦，职责清晰
- **延迟初始化**：LLM 在首次 /chat 请求时才创建，无 API Key 也能启动
- **全局异常处理**：5 种异常类型 → 统一 JSON 格式，保留日志
- **企业级数据模型**：软删除、审计字段、外键约束、JSON 字段存检索来源
- **ReAct Agent**：Agent 自主判断是否检索知识库，而非无条件检索
- **安全默认值**：所有敏感配置通过 .env 注入，代码中仅有开发占位值

## 后续规划

- [ ] 多轮对话记忆（Agent Memory）
- [ ] Token 用量统计与成本核算
- [ ] 多知识库支持
- [ ] 流式输出（SSE）
- [ ] 文档增量更新
- [ ] 前端 UI（Vue / React）
- [ ] Docker Compose 一键部署
- [ ] 单元测试 + 集成测试
- [ ] CI/CD（GitHub Actions）
