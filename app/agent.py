from langchain_openai import ChatOpenAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langgraph.prebuilt import create_react_agent
from app.knowledge_base import load_vector_db, search_from_kb
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage
from app.config import OPENAI_API_KEY, OPENAI_BASE_URL, MODEL_NAME
import logging
import json
from typing import AsyncIterator

logger = logging.getLogger("rag-api.agent")

# 延迟初始化：模块导入时不创建 LLM、Agent、Embeddings
_llm = None
_agent = None
_embeddings = None

# 缓存当前 LLM 参数，变化时重建
_cached_params: dict = {}


def get_embeddings():
    """延迟加载 BGE 模型（首次调用时才下载/加载）"""
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-zh-v1.5")
    return _embeddings


# 兼容旧引用
embeddings = None  # 模块导入时不触发加载，通过 get_embeddings() 获取

# 定义检索工具
@tool
def knowledge_search(query: str):
    """当用户询问文档内容、公司信息、业务、产品、技术等知识库相关问题时必须调用此工具"""
    emb = get_embeddings()
    vector_db = load_vector_db(embeddings=emb)
    if vector_db is None:
        return "知识库暂无文档，请先上传文档后再提问。"
    docs = search_from_kb(vector_db, query)
    content = "\n".join([doc.page_content for doc in docs])
    return content

def _get_agent(
    temperature: float = 0.1,
    top_p: float = 0.9,
    max_tokens: int = 2048,
    model: str | None = None,
):
    """延迟初始化 LLM 和 Agent，参数变化时自动重建"""
    global _llm, _agent, _cached_params

    effective_model = model or MODEL_NAME
    current = {
        "temperature": temperature,
        "top_p": top_p,
        "max_tokens": max_tokens,
        "model": effective_model,
    }
    if _agent is not None and _cached_params == current:
        return _agent

    logger.info(
        f"创建 Agent: model={effective_model}, "
        f"temperature={temperature}, top_p={top_p}, max_tokens={max_tokens}"
    )
    _llm = ChatOpenAI(
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_BASE_URL,
        model=effective_model,
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
        streaming=True,
    )
    _agent = create_react_agent(_llm, [knowledge_search])
    _cached_params = current
    return _agent

def get_answer(
    user_query: str,
    history: list[dict] | None = None,
    temperature: float | None = None,
    top_p: float | None = None,
    max_tokens: int | None = None,
    model: str | None = None,
):
    """调用 Agent 回答问题，支持多轮对话 + LLM 动态参数

    history 格式: [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}, ...]
    """
    agent = _get_agent(
        temperature=temperature if temperature is not None else 0.1,
        top_p=top_p if top_p is not None else 0.9,
        max_tokens=max_tokens if max_tokens is not None else 2048,
        model=model,
    )
    messages = []

    # 加载历史消息（统一使用 LangChain Message 对象）
    if history:
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))

    # 当前问题（不使用元组简写，统一为 HumanMessage）
    messages.append(HumanMessage(content=user_query))

    resp = agent.invoke({"messages": messages})

    # 倒序查找最后一个有实际内容的 AIMessage
    # ReAct Agent 的返回中可能包含 ToolMessage / 空 AIMessage
    for msg in reversed(resp["messages"]):
        if isinstance(msg, AIMessage) and msg.content and msg.content.strip():
            logger.info(f"Agent 返回回答，长度: {len(msg.content)} 字符")
            return msg.content

    # 兜底：如果没有任何有效 AIMessage（极端情况）
    logger.warning(f"Agent 未返回有效 AIMessage，消息总数: {len(resp['messages'])}")
    return "[Agent 未生成有效回答，请重试]"


async def get_answer_stream(
    user_query: str,
    history: list[dict] | None = None,
    temperature: float | None = None,
    top_p: float | None = None,
    max_tokens: int | None = None,
    model: str | None = None,
) -> AsyncIterator[str]:
    """流式调用 Agent，逐 token yield SSE 事件

    每段 yield 是完整的 SSE data 行（不含换行），调用方负责拼 \n\n
    """
    agent = _get_agent(
        temperature=temperature if temperature is not None else 0.1,
        top_p=top_p if top_p is not None else 0.9,
        max_tokens=max_tokens if max_tokens is not None else 2048,
        model=model,
    )
    messages = []

    if history:
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=user_query))

    full_reply: list[str] = []
    async for event in agent.astream_events({"messages": messages}, version="v2"):
        kind = event.get("event", "")

        if kind == "on_tool_start":
            tool_name = event.get("name", "unknown")
            yield f'data: {json.dumps({"type": "tool_start", "tool": tool_name}, ensure_ascii=False)}'

        elif kind == "on_tool_end":
            yield f'data: {json.dumps({"type": "tool_end"}, ensure_ascii=False)}'

        elif kind == "on_chat_model_stream":
            chunk = event.get("data", {}).get("chunk")
            if chunk and chunk.content:
                full_reply.append(chunk.content)
                yield f'data: {json.dumps({"type": "token", "content": chunk.content}, ensure_ascii=False)}'

    logger.info(f"Agent 流式回答完成，长度: {len(''.join(full_reply))} 字符")
    full_text = "".join(full_reply)
    yield f'data: {json.dumps({"type": "done", "full_text": full_text}, ensure_ascii=False)}'