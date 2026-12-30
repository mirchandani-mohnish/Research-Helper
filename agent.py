import sys

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from tools import compare_to_baseline, list_runs, save_summary

load_dotenv()

TOOLS = [list_runs, compare_to_baseline, save_summary]
RULES = """You answer questions about experiment runs.
Use only numbers returned by the tools, and name the source file.
If the tools don't have the answer, say "I don't know".
After trying to save, always tell the user whether it was saved and the exact reason if not."""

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
agent = graph.compile(checkpointer=InMemorySaver())

question = sys.argv[1]
config = {"recursion_limit": 10, "configurable": {"thread_id": "1"}}
result = agent.invoke({"messages": [("user", question)]}, config)

while "__interrupt__" in result:
    print(result["__interrupt__"][0].value)
    answer = input("Save? (y/n) ").strip().lower()
    result = agent.invoke(Command(resume=answer), config)

for message in result["messages"]:
    for call in getattr(message, "tool_calls", []):
        print("TOOL:", call["name"], call["args"])
print("ANSWER:", result["messages"][-1].text)
