from langchain.tools import tool
from crawl4ai import AsyncWebCrawler
import asyncio
from agent_pipeline.classifier_tool import CRAWLED_CONTENT
import re

@tool
def crawl_and_extract(url: str) -> str:
    """Extracts raw text content from a webpage using an async crawler."""
    try:
        result = asyncio.run(AsyncWebCrawler().arun(url=url))
        markdown = result.markdown or "No markdown content found."
        CRAWLED_CONTENT[url] = markdown
        return markdown[:1000]
    except Exception as e:
        return f"Error during crawl: {str(e)}"

@tool
def search_in_crawled(url: str) -> str:
    """Search for GDP and inflation indicators in the previously crawled content."""
    content = CRAWLED_CONTENT.get(url, "")
    if not content:
        return "No content found for this URL."

    keywords = [
        r"(?i)\b(GDP|PIB|Produit intérieur brut)\b.{0,80}?\d[\d,.]+",
        r"(?i)\b(Inflation|CPI|Indice des prix)\b.{0,80}?\d[\d,.]+%"
    ]

    matches = []
    for pattern in keywords:
        matches += re.findall(pattern, content)

    if matches:
        return "\n".join(set(matches[:10]))
    else:
        return "No relevant economic data found."
