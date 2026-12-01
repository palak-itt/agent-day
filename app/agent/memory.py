import time, uuid
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from app.rag.store import CLIENT

# Mkae a memories collection in chromaDB
def mem_col():
    return CLIENT.get_or_create_collection("memories", metadata={"hnsw:space": "cosine"})

def make_memory_tools(user_id: str):
    @tool
    def remember(fact: str) -> str:
        """Save ONE durable fact about the user(preferences, role, stable context)
        Do NOT save small talk, one-off requests, or anything sensivitve like passwords.
        """
        col = mem_col()
        near = col.query(query_texts=[fact], n_results=1, where={"user_id": user_id})
        if near["ids"][0] and (1 - near["distances"][0][0]) > 0.9:
            return "already known"
        col.add(ids=[str(uuid.uuid4())], documents=[fact], metadatas=[{"user_id": user_id, "ts": time.time()}])
        return "saved"

    @tool
    def recall(query: str) -> str:
        """Search saved facts about the user. Use when the user's perferences or past context could change your answer"""
        r = mem_col().query(query_texts=[query], n_results=3, where={"user_id":user_id})
        facts = r["documents"][0] if r["documents"] else []
        return "\n".join(f"- {f}" for f in facts) or "no saved facts"

    return [remember, recall]

def window(messages, max_msgs=14):
    """Short-term trmimming: keep the last N messages, but start on a HumanMessage so we never begin with an orphaned tool result(API's reject that)"""
    if len(messages) <= max_msgs:
        return messages
    tail = messages[-max_msgs:]
    for i, m in enumerate(tail):
        if isinstance(m, HumanMessage):
            return tail[i:]
    return tail



