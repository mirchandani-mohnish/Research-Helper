"""Check that the model can choose the right tool for a question."""

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()  # reads GOOGLE_API_KEY from .env


# The model sees each function's name, arguments and docstring.
# The bodies are empty because this test only checks which tool it picks.
def list_runs() -> str:
    """List all experiment runs."""


def compare_to_baseline(run_id: str) -> str:
    """Compare one run's metrics with the baseline."""


model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
model_with_tools = model.bind_tools([list_runs, compare_to_baseline])

reply = model_with_tools.invoke("How did run_012 do against the baseline?")

if reply.tool_calls:
    print(reply.tool_calls)
else:
    print("No tool chosen. The model said:", reply.content)
