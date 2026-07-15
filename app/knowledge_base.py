from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
import os

LOADER_MAPPING = {
    ".pdf": PyPDFLoader,
    ".docx": Docx2txtLoader,
    ".txt": TextLoader
}

def load_document(file_path: str):
    ext = os.path.splitext(file_path)[1].lower()
    if ext not in LOADER_MAPPING:
        raise ValueError(f"不支持该文件格式: {ext}")
    loader = LOADER_MAPPING[ext](file_path)
    docs = loader.load()
    return docs

def split_text(docs, chunk_size=500, chunk_overlap=50):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "。", "，", " "]
    )
    chunks = splitter.split_documents(docs)
    return chunks

def create_vector_db(chunks, embeddings, save_path="./data/faiss_index"):
    """创建或增量追加 FAISS 向量库"""
    os.makedirs(save_path, exist_ok=True)

    # 已有索引则增量追加，否则新建
    if os.path.exists(os.path.join(save_path, "index.faiss")):
        vector_store = FAISS.load_local(
            save_path, embeddings, allow_dangerous_deserialization=True
        )
        vector_store.add_documents(chunks)
    else:
        vector_store = FAISS.from_documents(chunks, embeddings)

    vector_store.save_local(save_path)
    return vector_store

def load_vector_db(save_path="./data/faiss_index", embeddings=None):
    """加载 FAISS 向量库，索引不存在时返回 None（不崩溃）"""
    index_path = os.path.join(save_path, "index.faiss")
    if not os.path.exists(index_path):
        return None
    db = FAISS.load_local(
        save_path,
        embeddings,
        allow_dangerous_deserialization=True
    )
    return db

def search_from_kb(vector_db, query: str, top_k=3):
    results = vector_db.similarity_search(query, k=top_k)
    return results