#!/usr/bin/env python3
import os
import sys
from typing_extensions import TypedDict
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command, interrupt
from langgraph.graph import StateGraph, END

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

from langgraph.counter import *

class HumanLoopState(TypedDict):
    question : str
    human_answer : int | None
    count : int
    message : str

def ask_human_node(state):
    response = interrupt(state["question"])
    try:
        return {"human_answer" : int(response)}
    except(Exception):
        return {"human_answer" : None}

def process_response(state):
    if state["human_answer"] is None:
        return "ask_human_node"
    if state["human_answer"] < 0:
        return "count"
    return "count_down"

def count_down_node(state):
    return {"count" : state["count"] - state["human_answer"]}

def new_route_after_check(state):
    if state["count"] >= 3:
        return "done"
    return "ask_human_node"

if __name__ == "__main__":
    graph = StateGraph(HumanLoopState)

    graph.add_node("count", count_node)
    graph.add_node("count_down", count_down_node)
    graph.add_node("check", check_node)
    graph.add_node("ask_human", ask_human_node)
    graph.add_node("done", done_node)

    graph.set_entry_point("ask_human")

    graph.add_edge("done", END)
    graph.add_edge("count", "check")
    graph.add_edge("count_down", "check")

    graph.add_conditional_edges(
        "check",
        new_route_after_check,
        {
            "ask_human_node" : "ask_human",
            "done" : "done"
        }
    )
    graph.add_conditional_edges(
        "ask_human",
        process_response,
        {
            "count" : "count",
            "count_down" : "count_down",
            "ask_human_node" : "ask_human"
        }
    )

    app = graph.compile(checkpointer=MemorySaver())

    config = {"configurable" : {"thread_id" : "0"}}
    result = app.invoke(
        {
            "question" : "Enter Positive Number to Decriment Counter:",
            "human_answer" : None,
            "count" : 0,
            "message" : ""
        }, 
        config)
    
    while result.get("__interrupt__"):
        interrupted = result["__interrupt__"][0]
        user_input = input(f"\n{interrupted.value}\n> ")
        result = app.invoke(Command(resume=user_input), config)

    print(result)