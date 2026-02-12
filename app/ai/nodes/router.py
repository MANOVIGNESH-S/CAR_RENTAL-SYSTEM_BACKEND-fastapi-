from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from app.ai.states import AgentState
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3,
    max_retries=2,
    request_timeout=30
)


def router_node(state: AgentState):

    messages = state["messages"]
    last_message = messages[-1]

    if state.get("images") and len(state["images"]) > 0:
        return {"next_step": "damage_analysis_agent"}

    router_prompt = (
        "Classify the user's intent into ONE of the following:\n"
        "1. vehicle_search_agent : finding cars, prices, availability\n"
        "2. booking_agent : booking or renting a car\n"
        "3. payment_agent : paying, transaction, checkout\n"
        "4. general_responder : greetings, services, terms, policies, general questions\n"
        "5. trip_planner : requests for travel itineraries, sightseeing, or 'where to drive' suggestions.\n"
        "Reply with ONLY the category name."
    )

    response = llm.invoke([SystemMessage(content=router_prompt), last_message])
    intent = response.content.strip().lower()

    if intent in "payment_agent":
        return {"next_step": "payment_agent"}
    elif intent in "booking_agent":
        return {"next_step": "booking_agent"}
    elif intent in "vehicle_search_agent":
        return {"next_step": "vehicle_search_agent"}
    elif intent in "trip_planner":
        return {"next_step": "trip_planner"}
    else:
        return {"next_step": "general_responder"}