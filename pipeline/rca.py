import os
import json
from openai import OpenAI
from langgraph.graph import StateGraph, END
from typing import TypedDict, List
from prompts.templates import RCA_PROMPT

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ── LangGraph State ───────────────────────────────────────────────────────────

class RCAState(TypedDict):
    defect: dict
    context: str          # Retrieved similar cases from vectorstore
    root_cause: str
    recommendation: str


# ── Node functions ─────────────────────────────────────────────────────────────

def retrieve_context(state: RCAState) -> RCAState:
    """Retrieve similar past defect cases from the vectorstore."""
    try:
        from vectorstore.embeddings import query_similar
        defect_summary = json.dumps(state["defect"])
        results = query_similar(defect_summary, k=3)
        context = "\n".join(results) if results else "No similar historical cases found."
    except Exception:
        context = "No similar historical cases found."
    state["context"] = context
    return state


def analyze_root_cause(state: RCAState) -> RCAState:
    """Use OpenAI to generate root cause and recommendation."""
    defect = state["defect"]
    context = state["context"]

    prompt = RCA_PROMPT.format(
        defect_summary=json.dumps(defect, indent=2),
        context=context
    )

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a root cause analysis expert in industrial manufacturing. "
                        "Given a defect and similar historical cases, identify the most likely "
                        "root cause and a corrective action. Respond with valid JSON only."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)
        state["root_cause"] = result.get("root_cause", "Unable to determine root cause.")
        state["recommendation"] = result.get("recommendation", "No recommendation available.")
    except Exception as e:
        state["root_cause"] = f"Error during analysis: {e}"
        state["recommendation"] = "Please review manually."

    return state


# ── Build LangGraph pipeline ──────────────────────────────────────────────────

def build_rca_graph():
    graph = StateGraph(RCAState)
    graph.add_node("retrieve_context", retrieve_context)
    graph.add_node("analyze_root_cause", analyze_root_cause)
    graph.set_entry_point("retrieve_context")
    graph.add_edge("retrieve_context", "analyze_root_cause")
    graph.add_edge("analyze_root_cause", END)
    return graph.compile()


rca_graph = build_rca_graph()


# ── Public API ────────────────────────────────────────────────────────────────

def run_rca(defects: list[dict], vectorstore) -> list[dict]:
    """
    Run the LangGraph RCA pipeline for each detected defect.
    Returns a list of enriched defect dicts with root_cause and recommendation.
    """
    results = []
    for defect in defects:
        initial_state: RCAState = {
            "defect": defect,
            "context": "",
            "root_cause": "",
            "recommendation": ""
        }
        output = rca_graph.invoke(initial_state)
        results.append({
            **defect,
            "root_cause": output["root_cause"],
            "recommendation": output["recommendation"]
        })
    return results
