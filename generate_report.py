#!/usr/bin/env python3
"""Generate project report Word document."""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import datetime

doc = Document()

# ── Page margins ──
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

style = doc.styles['Normal']
font = style.font
font.name = 'Microsoft YaHei'
font.size = Pt(11)

# ═══════════════════════════════════════
# Cover
# ═══════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('企业级 RAG 智能问答平台')
run.font.size = Pt(28)
run.font.bold = True
run.font.color.rgb = RGBColor(0x0C, 0x0A, 0x09)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run('AI Knowledge Agent — 项目技术报告')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x71, 0x71, 0x7A)

doc.add_paragraph()

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = meta.add_run(f'生成日期：{datetime.date.today().strftime("%Y年%m月%d日")}\n'
                    '版本：v2.0\n'
                    '许可证：MIT')
run.font.size = Pt(11)
run.font.color.rgb = RGBColor(0xA1, 0xA1, 0xAA)

doc.add_page_break()

# ═══════════════════════════════════════
# TOC
# ═══════════════════════════════════════
doc.add_heading('目录', level=1)
for item in [
    '1. 项目概述',
    '2. 系统架构',
    '3. 技术栈',
    '4. 核心功能',
    '5. 项目结构',
    '6. API 接口文档',
    '7. 数据库设计',
    '8. 部署指南',
    '9. 设计亮点',
    '10. 环境变量配置',
]:
    p = doc.add_paragraph(item)
    p.paragraph_format.space_after = Pt(4)

doc.add_page_break()

# ═══════════════════════════════════════
# 1. 项目概述
# ═══════════════════════════════════════
doc.add_heading('1. 项目概述', level=1)
doc.add_paragraph(
    '企业级 RAG 智能问答平台（AI Knowledge Agent）是一套面向求职/作品集展示的生产级 AI SaaS 应用。'
    '平台支持上传 PDF、DOCX、TXT 文档构建私有知识库，基于 LangGraph ReAct Agent 框架配合 DeepSeek 大模型'
    '实现智能检索与精准生成回答。'
)
doc.add_paragraph(
    '系统采用前后端分离架构，前端使用 React + TypeScript + Vite + Tailwind CSS v4 构建现代化管理界面，'
    '后端基于 Python FastAPI 提供 RESTful API，数据层采用 MySQL + FAISS 双重存储，'
    '并通过 Docker Compose 实现一键部署。'
)

doc.add_heading('1.1 项目背景', level=2)
doc.add_paragraph(
    '在企业知识管理场景中，大量非结构化文档（PDF、Word、TXT）难以被快速检索和利用。'
    '传统的全文搜索仅能匹配关键词，无法理解语义。本平台将 RAG（Retrieval-Augmented Generation）技术'
    '落地为可用的企业级产品，通过向量检索 + 大模型生成，实现"上传即问答"的智能体验。'
)

doc.add_heading('1.2 适用场景', level=2)
for s in [
    '企业知识库问答：员工上传内部文档，向 AI 提问获取精准答案',
    '技术文档辅助：开发者上传 API 文档、技术白皮书，快速检索关键信息',
    '学习研究：学生/研究者上传论文、教材，构建个人知识库',
    '作品集展示：全栈项目展示，体现工程化能力和 AI 技术深度',
]:
    doc.add_paragraph(s, style='List Bullet')

# ═══════════════════════════════════════
# 2. 系统架构
# ═══════════════════════════════════════
doc.add_heading('2. 系统架构', level=1)
doc.add_paragraph(
    '系统采用经典的三层架构，前端通过 HTTP/JWT 与后端通信，后端整合向量检索引擎和大模型推理服务。'
)

doc.add_heading('2.1 架构图', level=2)
arch = doc.add_paragraph()
run = arch.add_run(
    '+--------------------------------------------------+\n'
    '|            Frontend (React 18 + TypeScript)       |\n'
    '|  Vite + Tailwind CSS v4 + Code Splitting         |\n'
    '|  Login | Dashboard | Chat | Documents | Settings  |\n'
    '+-------------------------+------------------------+\n'
    '                          | HTTP REST / JWT Auth\n'
    '+-------------------------+------------------------+\n'
    '|            Backend (FastAPI + Uvicorn)            |\n'
    '|  /login /register /chat /upload /documents        |\n'
    '|  /conversations /dashboard/stats /me              |\n'
    '+---+-+----------------+----+-----------------------+\n'
    '    |                  |     |\n'
    '+---v---+  +----------v--+  +--v--------------+\n'
    '| MySQL |  |    FAISS    |  |  DeepSeek V4    |\n'
    '| (ORM) |  | (Vector DB) |  |  (OpenAI SDK)   |\n'
    '+-------+  +-------------+  +-----------------+'
)
run.font.name = 'JetBrains Mono'
run.font.size = Pt(8)

doc.add_heading('2.2 请求流程', level=2)
doc.add_paragraph(
    '用户提问 → FastAPI → LangGraph ReAct Agent 分析意图 → '
    '[如需检索] Embedding → FAISS 搜索 → Top-K 片段召回 → '
    '拼接 Prompt → DeepSeek 生成 → 返回 Markdown 答案'
)

doc.add_heading('2.3 Agent 决策逻辑', level=2)
doc.add_paragraph(
    'Agent 基于 LangGraph ReAct 模式运行，每次对话自动判断是否需要调用知识库检索工具。'
    '对于"你好"等闲聊问题，Agent 直接回答无需检索；对于"总结文档"等需要知识库的问题，'
    'Agent 自动调用 FAISS 检索并将结果注入上下文，实现智能工具调用。'
)

# ═══════════════════════════════════════
# 3. 技术栈
# ═══════════════════════════════════════
doc.add_heading('3. 技术栈', level=1)

tech_data = [
    ('前端', [
        'React 18 — 函数组件 + Hooks',
        'TypeScript — 类型安全',
        'Vite — 极速开发构建',
        'Tailwind CSS v4 — 原子化 CSS + Design Tokens',
        'react-markdown + react-syntax-highlighter',
        'Lucide React — 图标库',
    ]),
    ('后端', [
        'Python 3.12+',
        'FastAPI — 异步 Web 框架',
        'Uvicorn — ASGI 服务器',
        'Pydantic — 数据校验',
    ]),
    ('AI / Agent', [
        'LangGraph — ReAct Agent 编排',
        'LangChain — LLM 工具链',
        'DeepSeek V4 Pro — 大语言模型',
        'BAAI/bge-small-zh-v1.5 — Embedding 模型',
        'FAISS — 向量检索引擎',
    ]),
    ('数据层', [
        'MySQL 8.0 — 关系型数据库',
        'SQLAlchemy ORM',
        'PyMySQL — 数据库驱动',
    ]),
    ('认证 & 安全', [
        'PyJWT — JWT 签发与验证',
        'bcrypt — 密码哈希',
        'RBAC — Admin/Employee 双角色',
    ]),
    ('文档解析', [
        'PyPDF — PDF 提取',
        'python-docx + docx2txt — Word 解析',
    ]),
    ('DevOps', [
        'Docker Compose — 一键部署',
        'Nginx — 前端静态服务',
        'Vite Proxy — 开发代理',
    ]),
]

for i, (category, items) in enumerate(tech_data):
    doc.add_heading(f'3.{i + 1} {category}', level=2)
    for item in items:
        doc.add_paragraph(item, style='List Bullet')

# ═══════════════════════════════════════
# 4. 核心功能
# ═══════════════════════════════════════
doc.add_heading('4. 核心功能', level=1)

features = [
    ('认证系统', 'JWT 登录/注册，BCrypt 密码加密，Admin/Employee 双角色 RBAC 权限控制'),
    ('知识库管理', 'PDF/DOCX/TXT 上传，自动文本提取与切分，FAISS 向量索引，文档搜索与软删除'),
    ('AI 对话', 'ReAct Agent 自主决策检索，多轮对话历史，Markdown 渲染 + 代码高亮，'
     '停止生成 / 重新生成 / 代码块复制'),
    ('Dashboard', '文档/会话/消息/用户 四维统计，最近文档与最近对话实时展示，卡片点击跳转'),
    ('模型配置', '动态切换 LLM 模型（DeepSeek V4 Pro / Chat / Reasoner），'
     'Temperature / Top P / Max Tokens 滑块调节'),
    ('流式输出', 'SSE 流式传输，实时逐字渲染 AI 回答，AbortController 支持中断'),
]

for i, (title, desc) in enumerate(features):
    doc.add_heading(f'4.{i + 1} {title}', level=2)
    doc.add_paragraph(desc)

# ═══════════════════════════════════════
# 5. 项目结构
# ═══════════════════════════════════════
doc.add_heading('5. 项目结构', level=1)

structure = doc.add_paragraph()
run = structure.add_run(
    'ai-knowledge-agent/\n'
    '├── main.py                        # FastAPI 入口\n'
    '├── app/\n'
    '│   ├── agent.py                   # LangGraph ReAct Agent\n'
    '│   ├── knowledge_base.py          # 文档加载·切分·FAISS\n'
    '│   ├── auth.py                    # JWT 依赖注入\n'
    '│   ├── security.py                # bcrypt·JWT 签发\n'
    '│   ├── config.py                  # .env 配置加载\n'
    '│   ├── database.py                # SQLAlchemy 引擎\n'
    '│   ├── models.py                  # ORM 模型\n'
    '│   └── crud.py                    # 数据库 CRUD\n'
    '├── sql/init.sql                   # MySQL 建表 DDL\n'
    '├── frontend/\n'
    '│   ├── src/\n'
    '│   │   ├── App.tsx                # 路由 + 代码拆分\n'
    '│   │   ├── index.css             # Tailwind + Design Tokens\n'
    '│   │   ├── lib/api.ts            # API 客户端\n'
    '│   │   ├── contexts/AuthContext   # 认证状态\n'
    '│   │   ├── components/\n'
    '│   │   │   ├── Layout.tsx        # 导航布局\n'
    '│   │   │   └── MarkdownRenderer   # Markdown 渲染\n'
    '│   │   └── pages/\n'
    '│   │       ├── LoginPage.tsx\n'
    '│   │       ├── DashboardPage.tsx\n'
    '│   │       ├── ChatPage.tsx       # 核心对话页\n'
    '│   │       ├── DocumentsPage.tsx\n'
    '│   │       └── SettingsPage.tsx\n'
    '│   └── vite.config.ts\n'
    '├── Dockerfile.backend\n'
    '├── Dockerfile.frontend\n'
    '├── docker-compose.yml             # 一键部署\n'
    '├── requirements.txt\n'
    '└── README.md'
)
run.font.name = 'JetBrains Mono'
run.font.size = Pt(8)

# ═══════════════════════════════════════
# 6. API 接口
# ═══════════════════════════════════════
doc.add_heading('6. API 接口文档', level=1)

doc.add_heading('6.1 认证模块', level=2)
for method, desc in [
    ('POST /login', '用户名 + 密码登录，返回 JWT Token'),
    ('POST /register', '管理员创建新用户（需 Admin Token）'),
    ('GET /me', '获取当前登录用户信息'),
]:
    doc.add_paragraph(f'{method} — {desc}')

doc.add_heading('6.2 业务模块', level=2)
for method, desc in [
    ('POST /chat', '知识库问答（支持 conversation_id 续接上下文）'),
    ('POST /chat/stream', 'SSE 流式问答'),
    ('POST /upload', '上传文档（Admin，支持 PDF/DOCX/TXT）'),
    ('GET /conversations', '获取当前用户会话列表'),
    ('GET /conversations/{id}/messages', '获取会话历史消息'),
    ('GET /documents', '文档列表（支持 ?keyword= 搜索）'),
    ('DELETE /documents/{id}', '软删除文档（Admin）'),
    ('GET /dashboard/stats', 'Dashboard 统计数据'),
]:
    doc.add_paragraph(f'{method} — {desc}')

doc.add_heading('6.3 调用示例', level=2)
doc.add_paragraph(
    '# 登录获取 Token\n'
    'curl -X POST http://127.0.0.1:8000/login \\\n'
    '  -H "Content-Type: application/json" \\\n'
    '  -d \'{"username":"admin","password":"admin123"}\''
)
doc.add_paragraph(
    '# 上传文档\n'
    'curl -X POST http://127.0.0.1:8000/upload \\\n'
    '  -H "Authorization: Bearer <TOKEN>" \\\n'
    '  -F "file=@knowledge.pdf"'
)
doc.add_paragraph(
    '# AI 问答\n'
    'curl -X POST http://127.0.0.1:8000/chat \\\n'
    '  -H "Content-Type: application/json" \\\n'
    '  -H "Authorization: Bearer <TOKEN>" \\\n'
    '  -d \'{"question":"总结知识库中的文档"}\''
)

# ═══════════════════════════════════════
# 7. 数据库设计
# ═══════════════════════════════════════
doc.add_heading('7. 数据库设计', level=1)

doc.add_heading('7.1 users 表', level=2)
doc.add_paragraph(
    'id INT (PK) | username VARCHAR(50) UNIQUE | display_name VARCHAR(100) | '
    'hashed_password VARCHAR(255) | role ENUM("admin","employee") | '
    'created_at DATETIME | deleted_at DATETIME'
)

doc.add_heading('7.2 documents 表', level=2)
doc.add_paragraph(
    'id INT (PK) | filename VARCHAR(255) | file_type VARCHAR(10) | '
    'file_size INT | file_path VARCHAR(500) | chunk_count INT | '
    'status VARCHAR(20) | uploaded_by INT FK→users | '
    'created_at DATETIME | deleted_at DATETIME'
)

doc.add_heading('7.3 conversations 表', level=2)
doc.add_paragraph(
    'id INT (PK) | user_id INT FK→users | title VARCHAR(255) | '
    'message_count INT | created_at DATETIME | updated_at DATETIME | '
    'deleted_at DATETIME'
)

doc.add_heading('7.4 messages 表', level=2)
doc.add_paragraph(
    'id INT (PK) | conversation_id INT FK→conversations | '
    'role ENUM("user","assistant") | content TEXT | token_count INT | '
    'created_at DATETIME'
)

# ═══════════════════════════════════════
# 8. 部署指南
# ═══════════════════════════════════════
doc.add_heading('8. 部署指南', level=1)

doc.add_heading('8.1 环境要求', level=2)
doc.add_paragraph('• Python 3.12+')
doc.add_paragraph('• Node.js 18+')
doc.add_paragraph('• MySQL 5.7+ 或 Docker')

doc.add_heading('8.2 Docker Compose（推荐）', level=2)
doc.add_paragraph(
    'git clone https://github.com/qz1013357439-dot/ai-knowledge-agent.git\n'
    'cd ai-knowledge-agent\n'
    'cp .env.example .env  # 编辑填入 OPENAI_API_KEY\n'
    'docker compose up -d'
)
doc.add_paragraph('前端 → http://localhost (端口 80)')
doc.add_paragraph('后端 → http://localhost:8000')
doc.add_paragraph('Swagger → http://localhost:8000/docs')
doc.add_paragraph('默认管理员：admin / admin123')

doc.add_heading('8.3 手动部署', level=2)
doc.add_paragraph(
    '# 后端\n'
    'python -m venv venv && venv\\Scripts\\activate\n'
    'pip install -r requirements.txt\n'
    'cp .env.example .env\n'
    'python main.py\n\n'
    '# 前端\n'
    'cd frontend && npm install && npm run dev'
)

doc.add_heading('8.4 服务端口一览', level=2)
doc.add_paragraph('• 前端 (Docker)：80')
doc.add_paragraph('• 前端 (Dev)：5173')
doc.add_paragraph('• 后端 API：8000')
doc.add_paragraph('• MySQL：3307（宿主机）')

# ═══════════════════════════════════════
# 9. 设计亮点
# ═══════════════════════════════════════
doc.add_heading('9. 设计亮点', level=1)

highlights = [
    ('工程化分层',
     'API / Agent / RAG / Data / Config 五层解耦，职责清晰，便于维护和扩展'),
    ('延迟初始化',
     'LLM 和 Embedding 在首次请求时才加载，无 API Key 也能启动服务，降低冷启动风险'),
    ('全局异常处理',
     'LLM 调用失败、数据库异常、参数校验错误均返回统一 JSON，前端统一拦截'),
    ('反 AI 通用美学',
     '琥珀色(#F59E0B)点缀 + JetBrains Mono + Space Grotesk，暗色极简设计'),
    ('企业级交互',
     '会话管理 · 停止生成 · 重新生成 · 代码块复制 · Markdown 完整渲染'),
    ('安全设计',
     '.env 敏感配置 · bcrypt 密码哈希 · JWT 过期验证 · RBAC 角色控制'),
    ('SSE 流式输出',
     'Server-Sent Events 实现 AI 回答逐字渲染，AbortController 支持中断'),
    ('Docker 化',
     '前端 Nginx + 后端 Uvicorn + MySQL 三容器编排，docker compose up -d 一键部署'),
    ('代码拆分',
     'React.lazy + Suspense 动态导入 Dashboard/Documents/Settings，优化首屏'),
]
for title, desc in highlights:
    doc.add_heading(title, level=2)
    doc.add_paragraph(desc)

# ═══════════════════════════════════════
# 10. 环境变量
# ═══════════════════════════════════════
doc.add_heading('10. 环境变量配置', level=1)

env_table = doc.add_table(rows=6, cols=3)
env_table.style = 'Light Grid Accent 1'
headers = env_table.rows[0].cells
headers[0].text = '变量名'
headers[0].paragraphs[0].runs[0].font.bold = True
headers[1].text = '说明'
headers[1].paragraphs[0].runs[0].font.bold = True
headers[2].text = '默认值'
headers[2].paragraphs[0].runs[0].font.bold = True

env_data = [
    ('OPENAI_API_KEY', 'DeepSeek API Key', '（必填）'),
    ('OPENAI_BASE_URL', 'API 地址', 'https://api.deepseek.com'),
    ('MODEL_NAME', '模型名称', 'deepseek-v4-pro'),
    ('DATABASE_URL', 'MySQL 连接串', 'mysql+pymysql://root:...'),
    ('JWT_SECRET_KEY', 'JWT 签名密钥', '（生产环境务必修改）'),
]
for i, (k, v, d) in enumerate(env_data, 1):
    env_table.rows[i].cells[0].text = k
    env_table.rows[i].cells[1].text = v
    env_table.rows[i].cells[2].text = d

# ── Save ──
desktop = r'C:\Users\L\Desktop'
filename = f'{desktop}\\企业级 RAG 智能问答平台.docx'
doc.save(filename)
print(f'Done: {filename}')
