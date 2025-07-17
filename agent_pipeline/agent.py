import os
import time
from tenacity import retry, stop_after_attempt, wait_fixed
from langchain_ollama import OllamaLLM
from langchain.agents import initialize_agent, Tool
from langchain.agents.agent_types import AgentType
from agent_pipeline.tools import classify, extract, validate

# === Clean path helper ===
def clean_path(path: str) -> str:
    return path.replace("html:", "").strip()

# === Retry wrapper for safety ===
@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def safe_llm_call(prompt):
    return llm.invoke(prompt)

# === Initialize local Ollama ===
llm = OllamaLLM(model="mistral:instruct", 
                temperature=0.3, 
                max_tokens=1024
                )


# === Wrapped tools with logging and delay ===
def classify_with_delay(path: str):
    time.sleep(1)
    real_path = clean_path(path)
    print(f"[🔍] Classifying: {real_path}")
    result = classify(real_path)
    print(f"[✅] Classification result: {result}")
    return result or "unknown"

def extract_with_delay(path: str):
    time.sleep(1)
    real_path = clean_path(path)
    print(f"[🔍] Extracting: {real_path}")
    result = extract(real_path)
    print(f"[✅] Extraction result: {result}")
    if "No indicators" in result or "❌" in result:
        return "⚠️ Extraction failed or returned no indicators. Skipping validation."
    return result

def validate_with_delay(path: str):
    time.sleep(1)
    real_path = clean_path(path)
    if not os.path.exists(real_path):
        print(f"[⚠️] Skipping validation — file does not exist: {real_path}")
        return "⚠️ Skipped: structured JSON not found."

    print(f"[🔍] Validating: {real_path}")
    result = validate(real_path)
    print(f"[✅] Validation result: {result}")
    return result or "Validation failed or empty result."

# === Register tools for the agent ===
tools = [
    Tool.from_function(
        name="classify",
        func=classify_with_delay,
        description="Classify the document type. Input: file path string."
    ),
    Tool.from_function(
        name="extract",
        func=extract_with_delay,
        description="Extract indicators. Input: file path string."
    ),
    Tool.from_function(
        name="validate",
        func=validate_with_delay,
        description="Validate results. Input: structured JSON file path."
    ),
]

# === Initialize the agent ===
agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
    handle_parsing_errors=True,
)

# === Define the prompt and file ===
html_input_file = "data/raw_scraped/page_1.html"
base_filename = os.path.splitext(os.path.basename(html_input_file))[0]
structured_json_file = f"data/structured/html/{base_filename}.json"

prompt = f"""
Classify the document at {html_input_file}.
Then extract all economic indicators from it and save them in JSON format.
Finally, validate the JSON structured output at {structured_json_file}.
"""

# === Run the agent ===
try:
    response = agent.invoke({"input": prompt})
    print("\n✅ Agent finished. Response:")
    print(response)
except Exception as e:
    print("\n❌ Agent failed due to error:")
    print(str(e))
