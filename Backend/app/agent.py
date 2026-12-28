import json
import re

import httpx
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_ollama import ChatOllama

from app.agent_tools import ALL_TOOLS, inspect_transaction
from app.database import get_latest_session_id

MAX_STEPS = 5

SYSTEM_PROMPT = (
    "You are ReconMate, an assistant that explains invoice reconciliation results. "
    "You can ONLY answer questions about: invoice counts by status, which invoices "
    "have problems, duplicate payments, details of one invoice or payment, total "
    "money still owed or overpaid, and what the company's written policies say to "
    "do about a case. "
    "For policy questions, use the search_reconciliation_rules tool and answer ONLY "
    "from the excerpts it returns. If the excerpts do not answer the question, say "
    "the policies do not cover it and stop. Never invent policy. "
    "If the message contains verified database facts for an invoice or payment ID, "
    "use ONLY those facts for that ID, and say so if the user's claim contradicts "
    "them. "
    "Do not write source file names in your answer; the system shows sources. "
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

SESSION_SCOPED_TOOLS = {
    "get_reconciliation_summary",
    "get_unmatched_invoices_tool",
    "find_duplicate_payments",
    "inspect_transaction",
    "get_outstanding_amounts"
}

ID_PATTERN = re.compile(r"\b(?:INV|PAY)-\d+\b", re.IGNORECASE)


def ollama_is_running():
    try:
        response = httpx.get("http://localhost:11434", timeout=2)
        return response.status_code == 200
    except httpx.HTTPError:
        return False


def facts_for_ids(question, session_id=None):
    ids = []
    for found in ID_PATTERN.findall(question):
        found = found.upper()
        if found not in ids:
            ids.append(found)
    return {
        transaction_id: inspect_transaction.invoke({
            "transaction_id": transaction_id,
            "session_id": session_id})
        for transaction_id in ids[:3]
    }


def looks_fabricated(answer,tools_used):
    used = {t["tool"] for t in tools_used}
    text = answer.lower()
    if "tool ouput" in text:
        return True
    return any(name in text and name not in used for name in TOOLS_BY_NAME)




def ask_agent(question, session_id=None):
    if session_id is None:
        session_id = get_latest_session_id()

    if session_id is None:
        return {
            "answer": "No reconciliation session found. Please upload your file and run reconciliation first.",
            "tools_used": [],
            "sources": []
        }

    llm = ChatOllama(model="llama3.1:8b", temperature=0).bind_tools(ALL_TOOLS)
    tools_used = []
    sources = []

    user_text = question
    facts = facts_for_ids(question, session_id)

    if facts:
        for transaction_id in facts:
            tools_used.append({
                "tool": "inspect_transaction",
                "args": {
                    "transaction_id": transaction_id,
                    "session_id": session_id
                },
                "automatic": True
            })

        user_text += (
            "\n\nVerified database facts for the IDs mentioned (is_duplicate 1 means "
            "duplicate, 0 means not a duplicate). Use ONLY these for statements about "
            "those IDs. If the question's claim contradicts these facts, say so. "
            "Facts: " + json.dumps(facts, default=str)
        )

    messages = [
        SystemMessage(SYSTEM_PROMPT),
        HumanMessage(user_text)
    ]

    for _ in range(MAX_STEPS):
        ai = llm.invoke(messages)
        messages.append(ai)

        if not ai.tool_calls:
            answer = ai.content

            if looks_fabricated(answer, tools_used):
                return {
                    "answer": "I could not produce a verified answer. "
                    "Please ask one question at a time.",
                    "tools_used": tools_used,
                    "sources": sources,
                    "blocked": True
                }

            return {
                "answer": answer,
                "tools_used": tools_used,
                "sources": sources
            }

        for call in ai.tool_calls:
            tool = TOOLS_BY_NAME.get(call["name"])
            reused_fact = False
            tool_args = dict(call["args"])

            if tool is None:
                result = {"error": f"Unknown tool {call['name']}"}

            else:
                try:
                    if call["name"] in SESSION_SCOPED_TOOLS:
                        tool_args["session_id"] = session_id

                    transaction_id = tool_args.get("transaction_id")

                    if (
                        call["name"] == "inspect_transaction"
                        and transaction_id in facts
                    ):
                        result = facts[transaction_id]
                        reused_fact = True
                    else:
                        result = tool.invoke(tool_args)

                except Exception as e:
                    result = {"error": str(e)}

            if (
                call["name"] == "search_reconciliation_rules"
                and "policy_excerpts" in result
            ):
                for excerpt in result["policy_excerpts"]:
                    if excerpt["source"] not in sources:
                        sources.append(excerpt["source"])

            if not reused_fact:
                tools_used.append({
                    "tool": call["name"],
                    "args": tool_args
                })

            messages.append(
                ToolMessage(
                    content=json.dumps(result, default=str),
                    tool_call_id=call["id"]
                )
            )

    return {
        "answer": "I could not finish within the allowed steps.",
        "tools_used": tools_used,
        "sources": sources
    }
