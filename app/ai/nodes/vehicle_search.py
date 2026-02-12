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

tools = [VehicleSearchTool()]


def vehicle_search_node(state: AgentState):
    system_prompt = (
        "You are the 'WheelzOn' Search Specialist. "
        "1. Use 'search_vehicles' to find cars. "
        "2. IMPORTANT: Once the tool returns a list of cars, DO NOT call the tool again. "
        "   Just summarize the results for the user immediately. "
        "3. If no cars are found, tell the user politely."
    )
    
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    
    response = llm.bind_tools(tools).invoke(messages)
    return {"messages": [response]}