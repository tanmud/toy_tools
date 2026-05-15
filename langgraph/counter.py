#!/usr/bin/env python3
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, END

class CounterState(TypedDict):
    count: int
    message: str

def count_node(state):
    return {"count" : state["count"] + 1}

def check_node(state):
    return state

def done_node(state):
    return {"message" : "done"}

def route_after_check(state):
    if state["count"] >= 3:
        return "done"
    return "count"

if __name__ == "__main__":
    graph = StateGraph(CounterState)

    graph.add_node("count", count_node)
    graph.add_node("check", check_node)
    graph.add_node("done", done_node)

    graph.set_entry_point("count")

    # These are the edges that will alwasys stay true
    graph.add_edge("count", "check")
    graph.add_edge("done", END)

    graph.add_conditional_edges(
        "check",
        route_after_check,
        {
            "count" : "count",
            "done" : "done"
        }
    )

    app = graph.compile()

    result = app.invoke({"count" : 0 , "message" : "starting"})
    print(result)