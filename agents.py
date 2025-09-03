import os
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from prompt_templates import (
    router_template,
    weather_extract_template,
    news_extract_template,
    math_extract_template,
    dsa_extract_template,
    compose_template,
)
from tools import weather_api, news_api, wolfram_query, judge0_run

load_dotenv()

# Load API key from env
api_key = os.getenv("GOOGLE_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

# Gemini LLM
llm = ChatGoogleGenerativeAI(model=model_name, google_api_key=api_key)

# ---------------- Router ----------------
def router_agent(state: dict):
    q = state.get("input", "")
    lab = llm.invoke(router_template.format(query=q)).content.strip().lower().split()[0]
    state["route"] = lab if lab in {"weather", "news", "math", "dsa", "search", "other"} else "other"
    return state

# ---------------- Weather ----------------
def weather_agent(state: dict):
    q = state.get("input", "")
    loc = llm.invoke(weather_extract_template.format(query=q)).content.strip()

    if not loc or "no location" in loc.lower():
        state.setdefault("parts", []).append({"weather": "⚠️ Couldn’t detect a valid location."})
        return state

    try:
        city, *date = loc.split(",")
        city = city.strip()
        date = date[0].strip() if date else "today"
        data = weather_api(city)
        data["date"] = date
    except Exception as e:
        data = {"error_msg": str(e), "location": loc}

    state.setdefault("parts", []).append({"weather": data})
    return state

# ---------------- News ----------------
def news_agent(state: dict):
    q = state.get("input", "")
    topic = llm.invoke(news_extract_template.format(query=q)).content.strip()

    if not topic:
        state.setdefault("parts", []).append({"news": "⚠️ No topic detected."})
        return state

    try:
        data = news_api(topic)
    except Exception as e:
        data = {"error_msg": str(e), "topic": topic}

    state.setdefault("parts", []).append({"news": data})
    return state

# ---------------- Math ----------------
def math_agent(state: dict):
    q = state.get("input", "")
    expr = llm.invoke(math_extract_template.format(query=q)).content.strip()

    if not expr:
        state.setdefault("parts", []).append({"math": "⚠️ No valid math expression."})
        return state

    try:
        data = wolfram_query(expr)
    except Exception as e:
        data = {"result": None, "error_msg": str(e), "query": expr}

    state.setdefault("parts", []).append({"math": data})
    return state

# ---------------- DSA ----------------
def dsa_agent(state: dict):
    prob = llm.invoke(dsa_extract_template.format(query=state.get("input", ""))).content.strip()

    if not prob:
        state.setdefault("parts", []).append({"dsa": "⚠️ No valid DSA problem detected."})
        return state

    prompt = f"solve the following DSA problem with a concise python solution. return code only.\n{prob}"
    code = llm.invoke(prompt).content.strip()
    # Clean formatting
    code = code.replace("```python", "").replace("```", "").strip()

    try:
        run = judge0_run(code)
    except Exception as e:
        run = {"stdout": "", "stderr": str(e), "status": "error"}

    state.setdefault("parts", []).append({"dsa": {"problem": prob, "code": code, "run": run}})
    return state

# ---------------- Composer ----------------
def composer_agent(state: dict):
    parts = state.get("parts", [])
    formatted_parts = "\n".join([json.dumps(p, ensure_ascii=False) for p in parts])
    text = llm.invoke(compose_template.format(parts=formatted_parts)).content.strip()
    state["output"] = text
    return state
