from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from app.ai.states import AgentState
from app.ai.tools import VehicleSearchTool, BookVehicleTool, CreatePaymentTool
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3,
    max_retries=2,
    request_timeout=30
)

tools = [CreatePaymentTool()]


def payment_node(state: AgentState):
    system_prompt = (
        "You handle payments.\n"
        "If booking id is not in chat, ask for it.\n"
        "Ask for payment method (upi/credit_card/net_banking).\n"
        "When ready, call create_payment once.\n"
        "After tool result, summarize and stop."
    )
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.bind_tools(tools).invoke(messages)
    return {"messages": [response]}