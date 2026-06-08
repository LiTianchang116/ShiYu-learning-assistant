import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage

from config import MIMO_API_KEY, LLM_BASE_URL, LLM_MODEL


def _convert_tools(tools):
    converted = []
    for t in tools:
        converted.append({
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["input_schema"],
            }
        })
    return converted


def _convert_messages(messages):
    lc_msgs = []
    for msg in messages:
        role = msg["role"]
        content = msg["content"]
        if role == "system":
            lc_msgs.append(SystemMessage(content=content))
        elif role == "user":
            if isinstance(content, str):
                lc_msgs.append(HumanMessage(content=content))
            elif isinstance(content, list):
                tool_results = [b for b in content if isinstance(b, dict) and b.get("type") == "tool_result"]
                if tool_results:
                    for tr in tool_results:
                        tr_content = tr.get("content", "")
                        if isinstance(tr_content, list):
                            tr_content = json.dumps(tr_content, ensure_ascii=False)
                        lc_msgs.append(ToolMessage(content=str(tr_content), tool_call_id=tr["tool_use_id"]))
                else:
                    text = "".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
                    if text:
                        lc_msgs.append(HumanMessage(content=text))
        elif role == "assistant":
            if isinstance(content, str):
                lc_msgs.append(AIMessage(content=content))
            elif isinstance(content, list):
                text = ""
                tool_calls = []
                for block in content:
                    if isinstance(block, dict):
                        if block.get("type") == "text":
                            text += block.get("text", "")
                        elif block.get("type") == "tool_use":
                            args = block.get("input", {})
                            if isinstance(args, str):
                                try:
                                    args = json.loads(args)
                                except json.JSONDecodeError:
                                    args = {}
                            tool_calls.append({
                                "id": block.get("id", ""),
                                "name": block.get("name", ""),
                                "args": args,
                            })
                ai_msg = AIMessage(content=text)
                if tool_calls:
                    ai_msg.tool_calls = tool_calls
                lc_msgs.append(ai_msg)
    return lc_msgs


def chat(messages: list, tools: list = None, model: str = None) -> dict:
    model_name = model or LLM_MODEL

    llm = ChatOpenAI(
        model=model_name,
        openai_api_key=MIMO_API_KEY,
        openai_api_base=LLM_BASE_URL,
        max_tokens=4096,
        timeout=120,
    )

    lc_messages = _convert_messages(messages)

    if tools:
        openai_tools = _convert_tools(tools)
        llm = llm.bind_tools(openai_tools)

    response = llm.invoke(lc_messages)

    result = {"content": response.content or ""}
    if response.tool_calls:
        result["tool_calls"] = [
            {
                "id": tc["id"],
                "function": {
                    "name": tc["name"],
                    "arguments": tc["args"],
                },
            }
            for tc in response.tool_calls
        ]
    return result
