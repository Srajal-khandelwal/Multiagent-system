import logging

from langchain.tools import tool
from tavily import TavilyClient

from src.config import settings

logger = logging.getLogger("research.search")

if not settings.tavily_api_key:
    logger.warning("TAVILY_API_KEY is not set; web_search will fail until configured.")

tavily_client = TavilyClient(api_key=settings.tavily_api_key)


@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information about the given query.
    Returns titles, URLs and snippets.
    """
    if not query or not query.strip():
        return "No search query provided."

    try:
        res = tavily_client.search(
            query=query,
            max_results=settings.search_max_results,
        )
    except Exception as exc:  # noqa: BLE001 - tool must always return a string
        logger.exception("Tavily search failed for query=%r", query)
        return f"Web search failed: {exc}"

    results = res.get("results", []) if isinstance(res, dict) else []
    if not results:
        return "No results found."

    out = []
    for r in results:
        out.append(
            f"title :{r.get('title', 'N/A')} \n"
            f"URL : {r.get('url', 'N/A')} \n"
            f"Snippet :{r.get('content', '')[:300]} \n"
        )
    return "\n----\n".join(out)
