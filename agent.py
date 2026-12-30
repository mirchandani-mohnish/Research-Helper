import sys

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from tools import compare_to_baseline, list_runs

load_dotenv()

TOOLS = [list_runs, compare_to_baseline]
RULES = """You answer questions about experiment runs.
Use only numbers returned by the tools, and name the source file.
If the tools don't have the answer, say "I don't know"."""

model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite").bind_tools(TOOLS)


def ask_model(state: MessagesState):
    reply = model.invoke([("system", RULES)] + state["messages"])
    return {"messages": [reply]}


graph = StateGraph(MessagesState)
graph.add_node("model", ask_model)
graph.add_node("tools", ToolNode(TOOLS))
graph.add_edge(START, "model")
graph.add_conditional_edges("model", tools_condition)
graph.add_edge("tools", "model")
agent = graph.compile()

question = sys.argv[1]
result = agent.invoke({"messages": [("user", question)]}, {"recursion_limit": 10})

for message in result["messages"]:
    for call in getattr(message, "tool_calls", []):
        print("TOOL:", call["name"], call["args"])
print("ANSWER:", result["messages"][-1].text)