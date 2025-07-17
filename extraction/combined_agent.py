# extraction/combined_agent.py

import json
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate

# === Load structured indicators ===
with open("data/structured/improved_structured_indicators.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# === Get latest value for key indicators ===
def latest_value(name):
    rows = [r for r in data if r.get("CanonicalIndicator", "").lower() == name.lower()]
    rows = sorted(rows, key=lambda x: x.get("Year", 0), reverse=True)
    return rows[0] if rows else None

inflation = latest_value("Inflation")
gdp = latest_value("GDP")
unemployment = latest_value("Unemployment")

# === Generate facts ===
facts = []
for entry in [inflation, gdp, unemployment]:
    if entry:
        facts.append(f"{entry['CanonicalIndicator']} in {entry['Year']}: {entry['Value']} {entry.get('Unit') or ''}")
fact_block = "\n".join(facts)

# === Generate reasoning summary ===
qa_prompt = PromptTemplate(
    input_variables=["facts", "question"],
    template="""
You are an economic analyst AI. Use the facts below to answer the user's question concisely and accurately.

Facts:
{facts}

User question:
{question}

Answer:
"""
)

# === Generate decision recommendation ===
decision_prompt = PromptTemplate(
    input_variables=["facts"],
    template="""
You are a macroeconomic policy advisor AI. Based on the economic indicators provided, give a clear recommendation on what macroeconomic action (if any) should be taken. Be concise.

Indicators:
{facts}

Recommendation:
"""
)

llm = Ollama(model="mistral:instruct", temperature=0.3)

qa_chain = qa_prompt | llm
decision_chain = decision_prompt | llm

# === Combine both ===
def combined_response(user_question):
    reasoning = qa_chain.invoke({"facts": fact_block, "question": user_question})
    decision = decision_chain.invoke({"facts": fact_block})

    print("\n📊 Indicator Summary:")
    print(fact_block)

    print("\n🧠 Answer:")
    print(reasoning.strip())

    print("\n⚖️ Policy Suggestion:")
    print(decision.strip())

# === Run CLI loop ===
if __name__ == "__main__":
    print("🔗 Combined Economic AI Assistant")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("❓ Your question: ")
        if user_input.lower() in {"exit", "quit"}:
            break
        combined_response(user_input)
        print("\n" + "-" * 50 + "\n")
