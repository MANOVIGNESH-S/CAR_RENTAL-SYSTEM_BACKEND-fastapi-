from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from app.ai.states import AgentState
from app.ai.memory import checkpointer
from app.ai.tools import VehicleSearchTool, BookVehicleTool, CreatePaymentTool
from app.ai.nodes import (
    router_node,
    vehicle_search_node,
    booking_node,
    payment_node,
    general_node,
    trip_planner_node,
    damage_analysis_node,
)
from dotenv import load_dotenv

load_dotenv()

tools = [VehicleSearchTool(), BookVehicleTool(), CreatePaymentTool()]

graph = StateGraph(AgentState)

graph.add_node("router", router_node)
graph.add_node("vehicle_search_agent", vehicle_search_node)
graph.add_node("booking_agent", booking_node)
graph.add_node("payment_agent", payment_node)
graph.add_node("general_responder", general_node)
graph.add_node("trip_planner", trip_planner_node)
graph.add_node("damage_analysis_agent", damage_analysis_node)
graph.add_node("tools", ToolNode(tools))

graph.add_edge(START, "router")


def get_next_step(state):
    return state["next_step"]


graph.add_conditional_edges(
    "router",
    get_next_step,
    {
        "vehicle_search_agent": "vehicle_search_agent",
        "booking_agent": "booking_agent",
        "payment_agent": "payment_agent",
        "general_responder": "general_responder",
        "trip_planner": "trip_planner",
        "damage_analysis_agent": "damage_analysis_agent",
    },
)

graph.add_conditional_edges("vehicle_search_agent", tools_condition)
graph.add_conditional_edges("booking_agent", tools_condition)
graph.add_conditional_edges("payment_agent", tools_condition)


def route_tools(state):
    return state["next_step"]


graph.add_conditional_edges(
    "tools",
    route_tools,
    {
        "vehicle_search_agent": "vehicle_search_agent",
        "booking_agent": "booking_agent",
        "payment_agent": "payment_agent",
    },
)

graph.add_edge("general_responder", END)
graph.add_edge("trip_planner", END)
graph.add_edge("damage_analysis_agent", END)

app = graph.compile(checkpointer=checkpointer)

try:
    png_data = app.get_graph().draw_mermaid_png()
    with open("wheelzon_graph.png", "wb") as f:
        f.write(png_data)
    print("Graph successfully saved as 'wheelzon_graph.png'")
except Exception as e:
    print(
        f"Could not generate graph. Ensure you have 'pygraphviz' installed. Error: {e}"
    )
