from langchain.agents import create_agent

from src.tools.web_scraper import scrape_url
from src.models.llm import llm

def build_reader_agent() :
    return create_agent(
        model = llm,
        tools = [scrape_url]
    )