import os
import json
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI

# Ensure OpenAI API key is set
if "OPENAI_API_KEY" not in os.environ:
    raise EnvironmentError("Please set the OPENAI_API_KEY environment variable.")

# Define the state structure
class PlanningState(TypedDict):
    task: str
    plan: List[str]
    current_step: int
    results: List[str]
    final_answer: str | None

# Node: Planning
def planning_node(state: PlanningState) -> Dict[str, Any]:
    task = state["task"]
    llm = ChatOpenAI(temperature=0)
    prompt = (
        f"Given the task: {task}\n"
        "Break it into 3-6 clear, actionable steps. "
        "Return a JSON array of strings, e.g. ['step 1', 'step 2', ...]."
    )
    response = llm.invoke(prompt)
    plan_text = response.content.strip()
    try:
        plan = json.loads(plan_text)
        if not isinstance(plan, list):
            raise ValueError
    except Exception:
        # Fallback: split by newlines or commas
        plan = [step.strip() for step in plan_text.replace(",", "\n").splitlines() if step.strip()]
    return {
        "plan": plan,
        "current_step": 0,
        "results": [],
        "final_answer": None,
    }

# Node: Execution
def execution_node(state: PlanningState) -> Dict[str, Any]:
    current_step = state["current_step"]
    plan = state["plan"]
    if current_step >= len(plan):
        # Should not happen, but guard anyway
        return {"results": state["results"], "current_step": current_step}
    step = plan[current_step]
    llm = ChatOpenAI(temperature=0)
    prompt = (
        f"Execute the following step:\n\n{step}\n\n"
        "Provide a concise result for this step."
    )
    response = llm.invoke(prompt)
    result = response.content.strip()
    new_results = state["results"] + [result]
    return {
        "results": new_results,
        "current_step": current_step + 1,
    }

# Node: Decision
def should_continue(state: PlanningState) -> str:
    if state["current_step"] >= len(state["plan"]):
        return "finish"
    else:
        return "execution"

# Node: Finish
def finish_node(state: PlanningState) -> Dict[str, Any]:
    final_answer = "\n\n".join(state["results"])
    return {"final_answer": final_answer}

# Build the graph
graph = StateGraph(PlanningState)
graph.add_node("planning", planning_node)
graph.add_node("execution", execution_node)
graph.add_node("should_continue", should_continue)
graph.add_node("finish", finish_node)

graph.set_entry_point("planning")
graph.add_edge("planning", "execution")
graph.add_edge("execution", "should_continue")
graph.add_conditional_edges("should_continue", should_continue, {"finish": "finish", "execution": "execution"})
graph.add_edge("finish", END)

# Run the agent with a demo task
if __name__ == "__main__":
    demo_task = "Сравни Python и JavaScript"
    initial_state: PlanningState = {"task": demo_task, "plan": [], "current_step": 0, "results": [], "final_answer": None}
    final_state = graph.invoke(initial_state)

    print("\n=== План действий ===")
    for idx, step in enumerate(final_state["plan"], start=1):
        print(f"{idx}. {step}")

    print("\n=== Результаты шагов ===")
    for idx, res in enumerate(final_state["results"], start=1):
        print(f"Шаг {idx}:\n{res}\n")

    print("\n=== Итоговый ответ ===")
    print(final_state["final_answer"])
