# test_gemini.py
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", api_key=api_key)


resp = llm.invoke("Hello! Can you confirm Gemini is working?")
print(resp.content)
