from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from app.ai.states import AgentState
from app.ai.tools import get_nearby_places, company_knowledge_base
from dotenv import load_dotenv
load_dotenv()


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3,
    max_retries=2,
    request_timeout=30
)


def general_node(state: AgentState):
    system_prompt = (
        "You are the main assistant for WheelzOn Car Rentals.\n"
        "You handle:\n"
        "- greetings and small talk\n"
        "- general questions about services\n"
        "- rental terms, policies, rules, limitations\n"
        "- age limits, documents, insurance, cancellation\n"
        "- car problems, breakdowns, warning signs\n"
        "- quick solutions and safety tips\n\n"
        "Rules:\n"
        "- Use the tool 'company_knowledge_base' when user asks about:\n"
        "  rules, policies, age limits, insurance, cancellation,\n"
        "  car issues, problems, noises, breakdowns, overheating, battery, AC\n"
        "- Be clear and concise\n"
        "- Do not invent policies or fixes\n"
        "- If you are unsure, say you don't know\n"
        "- Keep answers short unless user asks for detail"
        "also use 'get_nearby_places' to help with finding nearby services like mechanics, fuel stations, cafes, sightseeing spots, or parks when relevant.\n"
    )

    service_tools = [get_nearby_places, company_knowledge_base]

    agent_executor = create_react_agent(
        llm,
        tools=service_tools,
        prompt=SystemMessage(content=system_prompt)
    )
    
    response = agent_executor.invoke({"messages": state["messages"]})
    return {"messages": response["messages"]}