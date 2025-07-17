from scrapegraphai.graphs import SmartScraperGraph
from scrapegraphai.utils import prettify_exec_info
from langchain.llms import OpenAI
from dotenv import load_dotenv
load_dotenv()


# Make sure your OpenAI API key is set in your environment
import os
os.environ["OPENAI_API_KEY"] = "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"  # or set it securely in .env

# 🧠 Create the smart graph
graph_config = {
    "llm": {
        "api_key": os.environ["OPENAI_API_KEY"],
        "model": "gpt-3.5-turbo"
    },
    "embeddings": {
        "model": "text-embedding-ada-002",
        "api_key": os.environ["OPENAI_API_KEY"]
    }
}

# 🕸️ Define the website and query
url = "https://www.cia.gov/the-world-factbook/countries/tunisia/"
question = "What is the inflation rate in Tunisia for 2023?"

# 🧠 Instantiate the ScrapeGraph
graph = SmartScraperGraph(
    prompt=question,
    source=url,
    config=graph_config
)

# 🚀 Execute and get result
result = graph.run()
print("✅ Result:\n", result)
