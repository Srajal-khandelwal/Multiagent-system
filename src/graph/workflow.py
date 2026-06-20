from langgraph.graph import StateGraph,START,END
from src.graph.state import graph_schema
from src.graph.nodes import search_node,scrape_node,report_node,critic_node

graph = StateGraph(graph_schema)

graph.add_node("search_node",search_node)
graph.add_node("scrape_node",scrape_node)
graph.add_node("report_node",report_node)
graph.add_node("critic_node",critic_node)

graph.add_edge(START,'search_node')
graph.add_edge('search_node','scrape_node')
graph.add_edge('scrape_node','report_node')
graph.add_edge('report_node','critic_node')
graph.add_edge('critic_node' , END)

final_graph = graph.compile()

