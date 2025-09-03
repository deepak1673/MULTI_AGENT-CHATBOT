import os
from langgraph.graph import StateGraph, END
from agents import router_agent, weather_agent, news_agent, math_agent, dsa_agent, composer_agent

wf = StateGraph(dict)

# add all nodes
wf.add_node("router", router_agent)
wf.add_node("weather", weather_agent)
wf.add_node("news", news_agent)
wf.add_node("math", math_agent)
wf.add_node("dsa", dsa_agent)
wf.add_node("compose", composer_agent)

wf.set_entry_point("router")

# routing function
def route_fn(state: dict):
    # first check if router_agent already set "route"
    r = state.get("route")
    if not r and "input" in state:
        text = state["input"].lower()
        if "weather" in text:
            r = "weather"
        elif "news" in text:
            r = "news"
        elif any(w in text for w in ["math", "calculate", "solve"]):
            r = "math"
        elif "dsa" in text or "algorithm" in text:
            r = "dsa"
        else:
            r = "compose"

    return r

# connect conditional edges
wf.add_conditional_edges(
    "router",
    route_fn,
    {
        "weather": "weather",
        "news": "news",
        "math": "math",
        "dsa": "dsa",
        "compose": "compose"
    }
)

# normal flow after agents
wf.add_edge("weather", "compose")
wf.add_edge("news", "compose")
wf.add_edge("math", "compose")
wf.add_edge("dsa", "compose")
wf.add_edge("compose", END)

# compile app
app = wf.compile()

def run_query(text: str):
    return app.invoke({"input": text})
