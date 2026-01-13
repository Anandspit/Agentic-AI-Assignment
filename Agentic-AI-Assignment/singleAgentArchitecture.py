from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI  # correct import

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    os.environ["GOOGLE_API_KEY"] = "AIzaSyDfjOK_ehpRPqcIFVvnwL_fQhOj6j6Axt4"

llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)

knowledge_base = {
    "password": "To reset your password, visit portal.company.com/reset and follow the instructions.",
    "vpn": "If VPN is not working, restart the VPN app, check internet, and reinstall if needed.",
    "software": "Software installation requires manager approval. Submit request via IT portal.",
    "phishing": "Do not click the link. Forward the email to security@company.com immediately."
}

from typing import TypedDict

class AgentState(TypedDict):
    ticket: str
    category: str
    response: str
    escalate: bool
    steps: list

def initial_state(ticket: str) -> AgentState:
    return {
        "ticket": ticket,
        "category": "",
        "response": "",
        "escalate": False,
        "steps": []
    }

def single_agent(state):
    ticket = state["ticket"].lower()
    state["steps"].append("Received ticket")


    prompt = f"""
You are a classifier.

Choose exactly ONE word from this list and return only that word:
password, vpn, software, phishing, unknown

Ticket: {state['ticket']}
Answer:
"""

    response = llm.invoke(prompt)
    print("Classifier response:", response.content)
    category_val = ""
    if isinstance(response.content, list) and response.content:
        first_item = response.content[0]
    if isinstance(first_item, dict) and 'text' in first_item:
        category_val = first_item['text'] or ""
    state["category"] = category_val.strip().lower()
    

    state["steps"].append(f"Classified as {state['category']}")

    if state["category"] in knowledge_base:
        state["response"] = knowledge_base[state["category"]]
        state["escalate"] = False
    else:
        state["response"] = "Unable to resolve. Escalating to IT support."
        state["escalate"] = True

    state["steps"].append("Generated response")
    return state

sg = StateGraph(AgentState)
sg.add_node("single_agent", single_agent)
sg.set_entry_point("single_agent")
sg.add_edge("single_agent", END)
single_agent_app = sg.compile()


ticket = "I forgot my password"
result = single_agent_app.invoke(initial_state(ticket))
print("Final State:", result)