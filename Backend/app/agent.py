import json
from langchain_core.messages import HumanMessage,SystemMessage,ToolMessage
from langchain_ollama import ChatOllama
from app.agent_tools import ALL_TOOLS
import httpx

MAX_STEPS = 5

SYSTEM_PROMPT = (
      "You are ReconMate, an assistant that explains invoice reconciliation results. "
    "You can ONLY answer questions about: invoice counts by status, which invoices "
    "have problems, duplicate payments, details of one invoice or payment, and "
    "total money still owed or overpaid. "
    "For anything else (customer behaviour, payment speed, trends, forecasts, "
    "advice) reply exactly: 'I can't answer that with the reconciliation data I "
    "have.' Do not use a tool to answer a different question than the one asked. "
    "Always use the tools to get facts. Never calculate or guess numbers. "
    "Quote invoice IDs, payment IDs and the numbers returned by the tools. "
    "All amounts are in Indian rupees (₹); never use $. "
    "If a tool returns an error or no data, say so plainly. "
    "Keep answers short and clear."
)

TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}


def ollama_is_running():
    try:
        response = httpx.get("http://localhost:11434", timeout=2)
        return response.status_code == 200
    except httpx.HTTPError:
        return False


def ask_agent(question):
    llm = ChatOllama(model="llama3.1:8b", temperature=0).bind_tools(ALL_TOOLS)
    messages = [SystemMessage(SYSTEM_PROMPT), HumanMessage(question)]
    tools_used = []

    for _ in range(MAX_STEPS):
        ai = llm.invoke(messages)
        messages.append(ai)

        if not ai.tool_calls:
            return {"answer": ai.content, "tools_used": tools_used}

        for call in ai.tool_calls:
            tool = TOOLS_BY_NAME.get(call["name"])
            if tool is None:
                result = {"error": f"Unknown tool {call["name"]}"}
            else:
                try:
                    result = tool.invoke(call["args"])
                except Exception as e:
                    result = {"error": str(e)}
            tools_used.append({"tool": call["name"], "args": call["args"]})
            messages.append(
                ToolMessage(content=json.dumps(result,default=str), tool_call_id = call["id"])
            )

    return {
        "answer": "I could not finish within the allowed steps.",
        "tools_used": tools_used,
    }