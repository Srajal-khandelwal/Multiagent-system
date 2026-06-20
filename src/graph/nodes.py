import logging
import time

from src.graph.state import graph_schema
from src.agents.reader_agent import build_search_agent
from src.agents.search_agents import build_reader_agent
from src.chains.writer_chain import writer_chain
from src.chains.critic_chain import critic_chain
from src.config import settings

logger = logging.getLogger("research.nodes")


def search_node(state: graph_schema) -> dict:
    topic = state["topic"]
    logger.info("search_node: topic=%r", topic)

    search_agent = build_search_agent()
    search_res = search_agent.invoke(
        {"messages": [("user", f"find recent , reliable and detailed information about : {topic}")]}
    )
    time.sleep(settings.node_pause_seconds)

    return {"search_content": search_res["messages"][-1].content}


def scrape_node(state: graph_schema) -> dict:
    topic = state["topic"]
    search_content = state["search_content"]
    logger.info("scrape_node: topic=%r", topic)

    reader_agent = build_reader_agent()
    reader_res = reader_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"Based on the following search results about '{topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{search_content[:800]}",
                )
            ]
        }
    )
    time.sleep(settings.node_pause_seconds)

    return {"scraped_content": reader_res["messages"][-1].content}


def report_node(state: graph_schema) -> dict:
    topic = state["topic"]
    search_content = state["search_content"]
    scraped_content = state["scraped_content"]
    logger.info("report_node: topic=%r", topic)

    research_combined = (
        f" \n search results : {search_content} \n "
        f"detailed scrapped result : {scraped_content} \n"
    )

    report = writer_chain.invoke(
        {
            "topic": topic,
            "research": research_combined[: settings.report_research_chars],
        }
    )
    return {"report": report}


def critic_node(state: graph_schema) -> dict:
    logger.info("critic_node: reviewing report")
    feedback = critic_chain.invoke({"report": state["report"]})
    return {"feedback": feedback}
