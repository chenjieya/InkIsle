from typing import Literal, NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt


class HealthState(TypedDict):
    pause_for_check: NotRequired[bool]
    resumed: NotRequired[bool]
    status: NotRequired[Literal["ok"]]


def mark_ready(_state: HealthState) -> HealthState:
    return {"status": "ok"}


def await_confirmation(_state: HealthState) -> HealthState:
    return {"resumed": interrupt({"kind": "health_check"}) is True}


def next_step(state: HealthState) -> Literal["await_confirmation", "__end__"]:
    return "await_confirmation" if state.get("pause_for_check") else END


builder = StateGraph(HealthState)
builder.add_node("mark_ready", mark_ready)
builder.add_node("await_confirmation", await_confirmation)
builder.add_edge(START, "mark_ready")
builder.add_conditional_edges("mark_ready", next_step)
builder.add_edge("await_confirmation", END)
health_graph = builder.compile()
