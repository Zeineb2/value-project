# extraction/decision_agent.py

import json
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate

# === Load indicators ===
with open("data/structured/improved_structured_indicators.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# === Filter recent indicators ===
def latest_value(indicator_name):
    relevant = [e for e in data if e.get("CanonicalIndicator", "").lower() == indicator_name.lower()]
    relevant = sorted(relevant, key=lambda x: x.get("Year", 0), reverse=True)
    return relevant[0] if relevant else None

inflation = latest_value("Inflation")
gdp = latest_value("GDP")
unemployment = latest_value("Unemployment")

# === Define simple decision rules ===
decisions = []

if inflation and inflation["Value"] > 6:
    decisions.append("Inflation is above 6%. Consider raising interest rates to control price stability.")

if gdp and gdp["Value"] < 2:
    decisions.append("GDP growth is low. Consider fiscal stimulus or monetary easing to boost the economy.")

if unemployment and unemployment["Value"] > 10:
    decisions.append("Unemployment is high. Consider labor market incentives and investment in job creation.")

if not decisions:
    decisions.append("No urgent macroeconomic action required based on the current indicators.")

# === Prepare reasoning text ===
facts = []
for e in [inflation, gdp, unemployment]:
    if e:
        facts.append(f"{e['CanonicalIndicator']} in {e['Year']}: {e['Value']} {e.get('Unit') or ''}")

fact_text = "\n".join(facts)
decision_text = "\n".join(decisions)

# === LLM Justification ===
llm = Ollama(model="mistral:instruct", temperature=0.3)

prompt = PromptTemplate(
    input_variables=["facts", "decisions"],
    template="""
You are a financial policy advisor AI. Based on the economic indicators provided, explain and justify the following policy decisions.

Indicators:
{facts}

Policy Recommendations:
{decisions}

Write a short and clear policy briefing (in English or French depending on question context).
"""
)

chain = prompt | llm
response = chain.invoke({"facts": fact_text, "decisions": decision_text})

print("\n🧠 Policy Briefing:\n")
print(response)
