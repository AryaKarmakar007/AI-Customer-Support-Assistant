from typing import TypedDict
from langgraph.graph import StateGraph, END
import sqlite3


# DATABASE SETUP


conn = sqlite3.connect("memory.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS conversations(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer TEXT,
    query TEXT
)
""")

conn.commit()


# STATE


class SupportState(TypedDict):
    customer: str
    query: str
    intent: str
    context: str
    response: str
    approval: bool


# MEMORY FUNCTIONS


def save_memory(customer, query):
    cursor.execute(
        "INSERT INTO conversations(customer, query) VALUES (?, ?)",
        (customer, query)
    )
    conn.commit()


def get_previous_issue(customer):

    cursor.execute(
        """
        SELECT query
        FROM conversations
        WHERE customer=?
        AND LOWER(query) NOT LIKE '%previous issue%'
        ORDER BY id DESC
        LIMIT 1
        """,
        (customer,)
    )

    result = cursor.fetchone()

    if result:
        return result[0]

    return "No previous issue found."



# INTENT CLASSIFIER


def classify_intent(state):

    query = state["query"].lower()

    if (
        ("previous" in query and "issue" in query)
        or "last issue" in query
        or "earlier issue" in query
    ):
        state["intent"] = "Memory"

    elif (
        "pricing" in query
        or "plan" in query
        or "subscription" in query
    ):
        state["intent"] = "Sales"

    elif (
        "password" in query
        or "account" in query
    ):
        state["intent"] = "Account"

    elif (
        "crash" in query
        or "error" in query
        or "login problem" in query
        or "configuration" in query
    ):
        state["intent"] = "Technical"

    elif (
        "refund" in query
        or "billing" in query
        or "invoice" in query
        or "payment" in query
    ):
        state["intent"] = "Billing"

    else:
        state["intent"] = "Sales"

    return state


# ROUTER


def route_query(state):
    return state["intent"]



# DEPARTMENT AGENTS


def sales_agent(state):

    state["response"] = "Sales department selected."

    return state


def account_agent(state):

    state["response"] = "Account department selected."

    return state


def technical_agent(state):

    state["response"] = "Technical Support department selected."

    return state


def billing_agent(state):

    state["response"] = "Billing department selected."

    return state


def memory_agent(state):

    previous = get_previous_issue(
        state["customer"]
    )

    state["response"] = (
        f"Your previous support issue was: {previous}"
    )

    return state



# RAG NODE


def rag_node(state):

    with open(
        "document.txt",
        "r",
        encoding="utf-8"
    ) as f:

        docs = f.read()

    state["context"] = docs

    state["response"] += (
        "\n\nRelevant information retrieved from company documents."
    )

    return state



# APPROVAL CHECK


def approval_node(state):

    query = state["query"].lower()

    risky_words = [
        "refund",
        "cancel",
        "closure",
        "compensation",
        "management"
    ]

    state["approval"] = any(
        word in query
        for word in risky_words
    )

    return state


def approval_route(state):

    if state["approval"]:
        return "human"

    return "supervisor"



# HUMAN APPROVAL NODE


def human_node(state):

    print("\nSupervisor approval required.")

    choice = input(
        "Approve request? (yes/no): "
    )

    state["response"] += (
        f"\nApproval Status: {choice}"
    )

    return state



# SUPERVISOR NODE


def supervisor_node(state):

    state["response"] += (
        "\n\nFinal response approved by supervisor."
    )

    return state



# BUILD LANGGRAPH


graph = StateGraph(SupportState)

graph.add_node(
    "classifier",
    classify_intent
)

graph.add_node(
    "Sales",
    sales_agent
)

graph.add_node(
    "Account",
    account_agent
)

graph.add_node(
    "Technical",
    technical_agent
)

graph.add_node(
    "Billing",
    billing_agent
)

graph.add_node(
    "Memory",
    memory_agent
)

graph.add_node(
    "rag",
    rag_node
)

graph.add_node(
    "approval",
    approval_node
)

graph.add_node(
    "human",
    human_node
)

graph.add_node(
    "supervisor",
    supervisor_node
)

graph.set_entry_point(
    "classifier"
)

graph.add_conditional_edges(
    "classifier",
    route_query
)

graph.add_edge(
    "Sales",
    "rag"
)

graph.add_edge(
    "Account",
    "rag"
)

graph.add_edge(
    "Technical",
    "rag"
)

graph.add_edge(
    "Billing",
    "rag"
)

graph.add_edge(
    "rag",
    "approval"
)

graph.add_conditional_edges(
    "approval",
    approval_route
)

graph.add_edge(
    "human",
    "supervisor"
)

graph.add_edge(
    "Memory",
    END
)

graph.add_edge(
    "supervisor",
    END
)

app = graph.compile()


# RUN APPLICATION


customer_name = input(
    "Enter customer name: "
)

query = input(
    "Enter query: "
)

result = app.invoke({

    "customer": customer_name,

    "query": query,

    "intent": "",

    "context": "",

    "response": "",

    "approval": False

})

print("\n========== RESPONSE ==========\n")

print(result["response"])

# Save only normal support queries
# Do NOT save memory recall queries

if "previous issue" not in query.lower():

    save_memory(
        customer_name,
        query
    )