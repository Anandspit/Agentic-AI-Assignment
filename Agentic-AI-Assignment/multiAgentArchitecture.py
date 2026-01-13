from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI  # correct import

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    os.environ["GOOGLE_API_KEY"] = "AIzaSyDfjOK_ehpRPqcIFVvnwL_fQhOj6j6Axt4"

llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)
print("Initialized LLM with model gemini-3-flash-preview")

knowledge_base = {
    "password": "To reset your password, visit portal.company.com/reset and follow the instructions.",
    "vpn": "If VPN is not working, restart the VPN app, check internet, and reinstall if needed.",
    "software": "Software installation requires manager approval. Submit request via IT portal.",
    "phishing": "Do not click the link. Forward the email to security@company.com immediately."
}

def initial_state(ticket):
    return {
        "ticket": ticket,
        "category": "",
        "response": "",
        "escalate": False,
        "steps": []
    }

def intake_agent(state):
    ticket = state["ticket"].lower()
    state["steps"].append("Intake agent received ticket")

    if "password" in ticket:
        state["category"] = "password"
    elif "vpn" in ticket:
        state["category"] = "vpn"
    elif "install" in ticket or "software" in ticket:
        state["category"] = "software"
    elif "phishing" in ticket:
        state["category"] = "phishing"
    else:
        state["category"] = "unknown"

    return state

def troubleshoot_agent(state):
    state["steps"].append("Troubleshoot agent processing")

    if state["category"] in knowledge_base:
        state["response"] = knowledge_base[state["category"]]
    return state


def escalation_agent(state):
    state["steps"].append("Escalation agent decision")

    if state["category"] == "unknown":
        state["response"] = "Unable to resolve. Escalating to IT support."
        state["escalate"] = True
    else:
        state["escalate"] = False

    return state


mg = StateGraph(dict)

mg.add_node("intake", intake_agent)
mg.add_node("troubleshoot", troubleshoot_agent)
mg.add_node("escalate", escalation_agent)

mg.set_entry_point("intake")
mg.add_edge("intake", "troubleshoot")
mg.add_edge("troubleshoot", "escalate")
mg.add_edge("escalate", END)

multi_agent_app = mg.compile()

print("Multi-agent system compiled")



test_tickets = [
    "I forgot my password",
    "VPN is not working",
    "I need Photoshop installed",
    "I received a phishing email",
    "My laptop is overheating"
]

for t in test_tickets:
    result = multi_agent_app.invoke(initial_state(t))
    print("\nTICKET:", t)
    print("Response:", result["response"])
    print("Escalate:", result["escalate"])
    print("Steps:", result["steps"])