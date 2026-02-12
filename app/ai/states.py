from typing import Annotated, TypedDict, List
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

load_dotenv()

# MAX_MESSAGES = 20
# KEEP_LAST = 4


# def summarizer(old: List[dict], new: List[dict]) -> List[dict]:
#     messages = old + new

#     if len(messages) <= MAX_MESSAGES:
#         return messages

#     llm = ChatGroq(
#         model="llama-3.3-70b-versatile",
#         temperature=0.3,
#         max_retries=2,
#         request_timeout=30,
#     )

#     # Summarize older messages, keep recent ones verbatim
#     to_summarize = messages[:-KEEP_LAST]
#     recent = messages[-KEEP_LAST:]

#     conversation = "\n".join(
#         f"{m['role'].capitalize()}: {m['content']}" for m in to_summarize
#     )

#     prompt = (
#         "Summarize the following conversation concisely. "
#         "Preserve key decisions, facts, and user preferences:\n\n"
#         f"{conversation}"
#     )

#     summary = llm.invoke([SystemMessage(content=prompt)])

#     return [
#         {"role": "system", "content": summary.content},
#         *recent,
#     ]


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    next_step: str
    images: list[str]