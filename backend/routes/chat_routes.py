from datetime import datetime

from fastapi import APIRouter, Form

from services.llm_client import chat
from memory import get_context_messages, add_message

router = APIRouter(prefix="/api/chat", tags=["通用对话"])

SYSTEM_PROMPT_BASE = "你是诗语，一个全能学习助手。用中文回复，简洁友好。"


@router.post("/send")
async def chat_send(
    message: str = Form(...),
    session_id: str = Form(...),
):
    today = datetime.now().strftime("%Y年%m月%d日")
    system_prompt = f"{SYSTEM_PROMPT_BASE}今天是{today}。"
    context = get_context_messages(session_id, "chat")
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(context)
    messages.append({"role": "user", "content": message})

    add_message(session_id, "chat", "user", message)

    resp = chat(messages)
    content = resp.get("content", "")

    add_message(session_id, "chat", "assistant", content[:500])

    return {"reply": content}
