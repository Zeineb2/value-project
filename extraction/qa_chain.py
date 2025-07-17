"""
extraction/qa_chain.py   –  LangChain ≥ 0.2, no deprecation warnings
"""

import json
from langchain_community.llms import Ollama        # new import path
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.schema.runnable import RunnablePassthrough

# ------- Load data ----------------------------------------------------------
DATA_FILE = "data/structured/improved_structured_indicators.json"
with open(DATA_FILE, "r", encoding="utf-8") as f:
    rows = json.load(f)

facts_text = "\n".join(
    f"{r['Year']} | {r['CanonicalIndicator']} = {r['Value']} {r['Unit'] or ''}"
    for r in rows
    if r.get("CanonicalIndicator") and r.get("Value") is not None
)

# ------- LLM ---------------------------------------------------------------
llm = Ollama(model="mistral:instruct", temperature=0.3)

prompt = PromptTemplate(
    input_variables=["question", "facts", "history"],
    template="""
You are an economic-analysis assistant.  Base your reply ONLY on the facts below.

Facts:
{facts}

Conversation so far:
{history}

User question:
{question}

Answer clearly and cite years/values where relevant.
"""
)

# Chat history
memory = ConversationBufferMemory(return_messages=False)

# Runnable pipeline: {vars} → prompt → llm  (no deprecated objects)
chain = (
    {
        "question": RunnablePassthrough(),
        "facts": lambda _: facts_text,
        "history": lambda _: memory.load_memory_variables({})["history"],
    }
    | prompt
    | llm
)

def ask(q: str):
    # Save user msg
    memory.save_context({"input": q}, {"output": ""})
    # Invoke chain
    answer = chain.invoke(q)
    # Save assistant reply
    memory.save_context({"input": ""}, {"output": answer})
    print("\n🧠", answer, "\n")

if __name__ == "__main__":
    print("Type 'exit' to quit.")
    while True:
        q = input("❓ ")
        if q.lower() in {"exit", "quit"}:
            break
        ask(q)
