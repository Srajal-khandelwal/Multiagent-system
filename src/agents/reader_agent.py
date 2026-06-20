from langchain.agents import create_agent

from src.tools.tavily_search import web_search
from src.models.llm import llm

def build_search_agent() :
    return create_agent(
        model = llm,
        tools = [web_search]
    )

