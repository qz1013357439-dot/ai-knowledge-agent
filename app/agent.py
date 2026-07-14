from langchain_openai import ChatOpenAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langgraph.prebuilt import create_react_agent
from app.knowledge_base import load_vector_db, search_from_kb
from langchain_core.tools import tool
from app.config import OPENAI_API_KEY, OPENAI_BASE_URL, MODEL_NAME

# 延迟初始化：模块导入时不创建 LLM 和 Agent
_llm = None
_agent = None

# 改用本地BGE‑small‑zh‑v1.5向量模型，不再依赖OpenAIEmbeddings
# 注意：embeddings 保持模块级初始化，因为 /upload 接口需要它
embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-zh-v1.5")

# 定义检索工具
@tool
def knowledge_search(query: str):
    """文档相关的问题才调用该工具"""
    vector_db = load_vector_db(embeddings=embeddings)
    docs = search_from_kb(vector_db, query)
    content = "\n".join([doc.page_content for doc in docs])
    return content

def _get_agent():
    """延迟初始化 LLM 和 Agent（首次调用 /chat 时才创建）"""
    global _llm, _agent
    if _agent is None:
        _llm = ChatOpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL,
            model=MODEL_NAME,
            temperature=0.1
        )
        _agent = create_react_agent(_llm, [knowledge_search])
    return _agent

def get_answer(user_query: str):
    agent = _get_agent()
    resp = agent.invoke({"messages": [("human", user_query)]})
    return resp["messages"][-1].content