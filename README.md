# 企业级 RAG 智能问答平台

> Enterprise RAG Q&A Platform — 企业级知识库智能问答系统

上传文档构建私有知识库，基于 LangGraph ReAct Agent + DeepSeek 大模型实现精准检索与回答。

**面向求职/作品集展示的生产级 AI SaaS 应用。**

![License](https://img.shields.io/badge/license-MIT-green) ![Python](https://img.shields.io/badge/Python-3.12%2B-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal) ![React](https://img.shields.io/badge/React-18-61dafb) ![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178c6) ![Tailwind](https://img.shields.io/badge/Tailwind-v4-38bdf8) ![LangGraph](https://img.shields.io/badge/LangGraph-ReAct-orange) ![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek%20V4-4d6bfe) ![FAISS](https://img.shields.io/badge/Vector-FAISS-ffd166) ![MySQL](https://img.shields.io/badge/DB-MySQL%208-4479a1) ![Docker](https://img.shields.io/badge/Deploy-Docker%20Compose-2496ed)

---

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│  Vite + Tailwind CSS · Space Grotesk · JetBrains Mono   │
│  Login │ Dashboard │ Chat │ Documents │ Settings         │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP / JWT
┌──────────────────────▼──────────────────────────────────┐
│                 Backend (FastAPI)                        │
│  /login  /register  /chat  /upload  /documents          │
│  /conversations  /dashboard/stats  /me                  │
└───┬──────────────┬──────────────┬───────────────────────┘
    │              │              │
┌───▼───┐  ┌──────▼──────┐  ┌───▼───────────┐
│ MySQL │  │   FAISS     │  │ DeepSeek V4   │
│ ORM   │  │ Vector DB   │  │ (OpenAI SDK)  │
└───────┘  └─────────────┘  └───────────────┘
```

## 核心功能

| 模块 | 功能 |
|------|------|
| 🔐 认证 | JWT 登录 · BCrypt 密码加密 · Admin/Employee RBAC |
| 📄 知识库 | PDF/DOCX/TXT 上传 · 文档解析 · 文本切分 · FAISS 向量索引 |
| 🤖 Agent | LangGraph ReAct · 自主判断是否检索知识库 · DeepSeek V4 Pro 动态切换 |
| 💬 对话 | SSE 流式输出 · 多轮对话 · 历史会话 · Markdown 渲染 · 代码高亮 · 停止/重新生成 · 代码块复制 |
| 📊 管理 | Dashboard 四维统计 · 统计卡片跳转 · 文档列表/搜索/软删除 · 用户管理 |
| ⚙️ 配置 | LLM 参数调优（Temperature / Top P / Max Tokens）· 模型切换 |
| 📱 移动端 | 响应式布局 · 抽屉式侧边栏 · 触屏优化 |

## 界面预览

| 登录 | Dashboard |
|------|-----------|
| ![登录](docs/screenshots/01-login.png) | ![Dashboard](docs/screenshots/02-dashboard.png) |

| 对话（新建） | AI 回答（RAG 检索 + SSE 流式输出） |
|-------------|-----------------------------------|
| ![对话](docs/screenshots/03-chat.png) | ![AI 回答](docs/screenshots/04-chat-answer.png) |

| 文档管理 | 模型配置 | 移动端 |
|----------|----------|--------|
| ![文档管理](docs/screenshots/05-documents.png) | ![模型配置](docs/screenshots/06-settings.png) | ![移动端](docs/screenshots/07-chat-mobile.png) |

## 技术栈

| 层 | 技术 |
|----|------|
| **Frontend** | React 18 · TypeScript · Vite · Tailwind CSS v4 · react-markdown · react-syntax-highlighter · Lucide Icons |
| **Backend** | Python 3.12+ · FastAPI · Uvicorn · Pydantic |
| **Agent** | LangGraph (`create_react_agent`) · LangChain |
| **LLM** | DeepSeek V4 Pro（兼容 OpenAI SDK）|
| **Embedding** | BAAI/bge-small-zh-v1.5（HuggingFace）|
| **Vector DB** | FAISS (cpu) |
| **Database** | MySQL 5.7+ · SQLAlchemy ORM |
| **Auth** | PyJWT · bcrypt |
| **Doc Parse** | PyPDF · python-docx · docx2txt |

## 项目结构

```
ai-knowledge-agent/
├── main.py                      # FastAPI 入口（路由 · 异常处理 · 启动）
├── app/
│   ├── agent.py                 # LangGraph ReAct Agent（延迟初始化）
│   ├── knowledge_base.py        # 文档加载 · 切分 · FAISS 向量库
│   ├── auth.py                  # JWT 依赖注入
│   ├── security.py              # bcrypt 密码 · JWT 签发验证
│   ├── config.py                # .env 配置加载
│   ├── database.py              # SQLAlchemy 引擎 + 连接池
│   ├── models.py                # ORM 模型
│   └── crud.py                  # 数据库 CRUD 操作
├── sql/
│   └── init.sql                 # MySQL 建表 DDL
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # 路由配置
│   │   ├── index.css            # Tailwind + Design Tokens
│   │   ├── lib/api.ts           # API 客户端（JWT 拦截 · 401 跳转）
│   │   ├── contexts/AuthContext.tsx  # 认证状态管理
│   │   ├── components/
│   │   │   ├── Layout.tsx       # 左侧导航 + 顶栏
│   │   │   └── MarkdownRenderer.tsx  # Markdown + 代码高亮
│   │   └── pages/
│   │       ├── LoginPage.tsx    # 登录页
│   │       ├── DashboardPage.tsx    # 统计主页
│   │       ├── ChatPage.tsx     # 对话页（核心）
│   │       ├── DocumentsPage.tsx    # 知识库管理
│   │       └── SettingsPage.tsx # 模型参数配置
│   └── vite.config.ts           # Vite 配置 + API 代理
├── Dockerfile.backend           # 后端镜像（Uvicorn）
├── Dockerfile.frontend          # 前端镜像（Nginx 静态服务）
├── docker-compose.yml           # 三容器编排（Nginx + Uvicorn + MySQL）
├── tests/                       # 测试用例
├── docs/screenshots/            # 界面截图
├── generate_report.py           # 项目技术报告生成脚本
├── .env.example                 # 环境变量模板
├── requirements.txt             # Python 依赖
└── README.md
```

## 快速开始

### 环境要求

- Python 3.12+
- Node.js 18+
- MySQL 5.7+

### 1. 克隆项目

```bash
git clone https://github.com/qz1013357439-dot/ai-knowledge-agent.git
cd ai-knowledge-agent
```

### 2. 后端配置

```bash
# 创建虚拟环境
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # macOS / Linux

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入 DeepSeek API Key 和 MySQL 连接信息

# 创建数据库
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS enterprise_rag DEFAULT CHARACTER SET utf8mb4;"
# 可选：导入建表脚本
mysql -u root -p enterprise_rag < sql/init.sql

# 启动后端
python main.py
# → http://127.0.0.1:8000
# → Swagger: http://127.0.0.1:8000/docs
```

### 3. 前端配置

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

默认管理员账号：`admin` / `admin123`

### 4. Docker Compose 一键部署（推荐）

```bash
cp .env.example .env   # 编辑填入 OPENAI_API_KEY 与 MYSQL_ROOT_PASSWORD
docker compose up -d
```

- 前端 → http://localhost （端口 80）
- 后端 → http://localhost:8000
- Swagger → http://localhost:8000/docs

> 💡 **网络受限时**：Embedding 模型默认从 HuggingFace 下载。若无法访问 huggingface.co，请先下载一次模型缓存到本地，然后设置环境变量 `HF_HUB_OFFLINE=1` 强制使用本地缓存（首次下载可用镜像 `HF_ENDPOINT=https://hf-mirror.com`）。

## API 接口

### 认证

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/login` | 用户名 + 密码登录 |
| POST | `/register` | 管理员创建新用户 |
| GET | `/me` | 获取当前用户信息 |

### 业务

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/chat` | 知识库问答 |
| POST | `/chat/stream` | SSE 流式问答 |
| POST | `/upload` | 上传文档（Admin）|
| GET | `/conversations` | 会话列表 |
| GET | `/conversations/{id}/messages` | 会话消息 |
| GET | `/documents` | 文档列表（支持 `?keyword=`） |
| DELETE | `/documents/{id}` | 删除文档（Admin） |
| GET | `/dashboard/stats` | Dashboard 统计 |

### 调用示例

```bash
# 登录
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# 上传文档
curl -X POST http://127.0.0.1:8000/upload \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@knowledge.pdf"

# 问答
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"question":"什么是RAG？"}'
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `OPENAI_API_KEY` | DeepSeek API Key | - |
| `OPENAI_BASE_URL` | API 地址 | `https://api.deepseek.com` |
| `MODEL_NAME` | 模型名称 | `deepseek-v4-pro` |
| `DATABASE_URL` | MySQL 连接串 | - |
| `JWT_SECRET_KEY` | JWT 签名密钥 | - |

## 设计亮点

- **工程化分层**：API / Agent / RAG / Data / Config 五层解耦
- **延迟初始化**：LLM 和 Embedding 在首次请求时才加载，无 API Key 也能启动
- **全局异常处理**：LLM / DB / 参数校验异常 → 统一 JSON 响应
- **反 AI 通用美学**：琥珀色点缀 + JetBrains Mono 代码字体 + 命令行提示符风格对话
- **企业级体验**：会话管理 · 停止生成 · 重新生成 · 代码块复制 · Markdown 渲染
- **SSE 流式输出**：逐字实时渲染 AI 回答，AbortController 支持随时中断
- **Docker 化**：前端 Nginx + 后端 Uvicorn + MySQL 三容器编排，一键部署
- **代码拆分**：React.lazy + Suspense 按需加载 Dashboard / Documents / Settings，优化首屏
- **安全默认值**：.env 注入敏感配置 · bcrypt 密码哈希 · JWT 过期验证 · RBAC 角色控制

## 待办事项

- [ ] 多知识库支持（知识库隔离与切换）
- [ ] 单元测试完善（pytest + 前端 Vitest）
- [ ] CI/CD（GitHub Actions 自动构建与部署）

## License

MIT
