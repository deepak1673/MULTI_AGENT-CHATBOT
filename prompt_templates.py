from langchain.prompts import PromptTemplate

router_template = PromptTemplate(
    input_variables=["query"],
    template=(
        "You are a classifier. Categorize the user query strictly into one of these labels:\n"
        "weather, news, math, dsa, search, other.\n"
        "Return only the single label (all lowercase), nothing else.\n\n"
        "Query: {query}\n"
        "Label:"
    ),
)

weather_extract_template = PromptTemplate(
    input_variables=["query"],
    template=(
        "Extract the location and date from the query.\n"
        "- Normalize the date to either 'today', 'tomorrow', or 'YYYY-MM-DD'.\n"
        "- If no date is given, assume 'today'.\n"
        "Return strictly in the format: <city>, <date>\n\n"
        "Query: {query}\n"
        "Answer:"
    ),
)

news_extract_template = PromptTemplate(
    input_variables=["query"],
    template=(
        "Extract the news topic keyword or short phrase from the query.\n"
        "Return only the topic as plain text, nothing else.\n\n"
        "Query: {query}\n"
        "Topic:"
    ),
)

math_extract_template = PromptTemplate(
    input_variables=["query"],
    template=(
        "Clean the math/computation query so it is ready for WolframAlpha.\n"
        "- Remove polite words like 'please', 'can you', etc.\n"
        "- Keep only the core math expression or question.\n\n"
        "Query: {query}\n"
        "Cleaned:"
    ),
)

dsa_extract_template = PromptTemplate(
    input_variables=["query"],
    template=(
        "Extract the coding/DSA problem statement from the query.\n"
        "Return only the exact problem text, no extra words.\n\n"
        "Query: {query}\n"
        "Problem:"
    ),
)

compose_template = PromptTemplate(
    input_variables=["parts"],
    template=(
        "You are a helpful chatbot. Merge the following structured parts into a concise, natural final answer.\n"
        "- Summarize weather as a human-friendly sentence.\n"
        "- Summarize news into short headlines with sources.\n"
        "- Present math results clearly.\n"
        "- If DSA problem: show problem, code, and result.\n\n"
        "Parts:\n{parts}\n\n"
        "Final Answer:"
    ),
)
