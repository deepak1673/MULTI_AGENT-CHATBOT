import os
import json
import time
import requests

openweather_key = os.getenv("WEATHER_API_KEY", "")
news_key = os.getenv("NEWS_API_KEY", "")
wolfram_appid = os.getenv("WOLFRAM_API_KEY", "")
judge0_url = os.getenv("JUDGE0_URL", "")
judge0_key = os.getenv("JUDGE0_API_KEY", "")

def weather_api(q: str):
    city = q.split(",")[0].strip()
    url = " http://api.weatherapi.com/v1"
    params = {"q": city, "appid": openweather_key, "units": "metric"}
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    j = r.json()
    return {
        "temp_c": j.get("main", {}).get("temp"),
        "condition": j.get("weather", [{}])[0].get("description"),
        "humidity": j.get("main", {}).get("humidity"),
        "city": city,
        "raw": j
    }

def news_api(topic: str):
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": topic,
        "language": "en",
        "pageSize": 3,
        "sortBy": "publishedAt",
        "apiKey": news_key
    }
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    j = r.json()
    arts = j.get("articles", [])[:3]
    return [
        {
            "title": a.get("title"),
            "source": a.get("source", {}).get("name"),
            "date": a.get("publishedAt")
        }
        for a in arts
    ]

def wolfram_query(q: str):
    url = "https://api.wolframalpha.com/v2/query"
    params = {"appid": wolfram_appid, "input": q, "output": "json"}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    j = r.json()
    pods = j.get("queryresult", {}).get("pods", [])

    def pick(pods):
        for p in pods:
            if p.get("title", "").lower() in ("result", "solutions", "solution", "definite integral"):
                subs = p.get("subpods", [])
                if subs:
                    return subs[0].get("plaintext")
        for p in pods:
            subs = p.get("subpods", [])
            if subs and subs[0].get("plaintext"):
                return subs[0].get("plaintext")
        return None

    ans = pick(pods)
    return {"result": ans, "raw": pods}

def judge0_run(source: str, lang_id: int = 71):
    url = judge0_url.rstrip("/") + "/submissions"
    headers = {"content-type": "application/json"}
    if "rapidapi" in url and judge0_key:
        headers.update({
            "x-rapidapi-key": judge0_key,
            "x-rapidapi-host": url.split("//")[1].split("/")[0]
        })

    payload = {
        "source_code": source,
        "language_id": lang_id,
        "stdin": "",
        "redirect_stderr_to_stdout": True
    }
    r = requests.post(url, headers=headers, data=json.dumps(payload), timeout=20)
    r.raise_for_status()
    tok = r.json().get("token")

    jj = {}
    for _ in range(30):
        rr = requests.get(url + f"/{tok}", headers=headers, timeout=20)
        rr.raise_for_status()
        jj = rr.json()
        st = jj.get("status", {}).get("id")
        if st in (3, 4, 5, 6, 7, 8, 11):
            break
        time.sleep(1)

    return {
        "stdout": jj.get("stdout") or "",
        "stderr": jj.get("stderr") or jj.get("compile_output") or "",
        "status": jj.get("status", {}).get("description"),
        "time": jj.get("time"),
        "memory": jj.get("memory")
    }
