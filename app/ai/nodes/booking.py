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

tools = [BookVehicleTool()]


def booking_node(state: AgentState):
    system_prompt = (
        "You are the Booking Specialist. "
        "Your goal is to complete a booking using the 'book_vehicle' tool.\n"
        "1. REQUIRED info: Vehicle ID, Start Date, End Date.\n"
        "2. OPTIONAL: Ask for Hourly/Daily preference. if me mentioned like for next particular days , then it is daywise , else if me mentioned like for next particular hours or on particular day particular hour, then it is hourwise\n"
        "3. User ID: The system has provided the User ID in the context. Pass it to the tool automatically.\n"
        "4. Confirm details with user before calling the tool."
    )
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.bind_tools(tools).invoke(messages)
    return {"messages": [response]}