"""The LangGraph pipeline: graph build + entry point.

``build_graph`` wires the four nodes (ScraperNode, ProductHunt, DesignNode,
SendNode) into a ``StateGraph`` over ``appState``. ``main`` runs it end-to-end.
"""

import asyncio
import datetime
import os

from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph

from newsletter.config import DEFAULT_REFERENCE_TIME  # noqa: F401  (re-exported)
from newsletter.design import DesignNode
from newsletter.scraper import ProductHunt, ScraperNode
from newsletter.send import SendNode
from newsletter.state import appState

# ---------------------------------------------------------------------------
# LangSmith / LangChain tracing configuration.
#
# The .env file (loaded via newsletter/__init__.py) already declares
# LANGCHAIN_API_KEY, LANGCHAIN_TRACING_V2, LANGCHAIN_ENDPOINT and
# LANGCHAIN_PROJECT. We pin the project name here so every graph execution
# lands in the "newsletter-automation" project regardless of what the env
# file says. As long as LANGCHAIN_TRACING_V2=true, LangChain automatically
# instruments LangGraph nodes, so all four nodes get traced end-to-end.
# ---------------------------------------------------------------------------
os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
os.environ.setdefault("LANGCHAIN_PROJECT", "newsletter-automation")

if os.getenv("LANGCHAIN_API_KEY") and os.getenv("LANGCHAIN_TRACING_V2") == "true":
    print(
        f"[tracing] LangSmith tracing enabled -> project={os.getenv('LANGCHAIN_PROJECT')}"
    )
else:
    print(
        "[tracing] LangSmith tracing disabled (set LANGCHAIN_TRACING_V2=true "
        "and LANGCHAIN_API_KEY to enable)"
    )


def build_graph():
    """Compile and return the newsletter pipeline graph.

    The graph runs ScraperNode and ProductHunt in parallel from START, both
    feeding into DesignNode, which flows to END. SendNode is registered but
    not yet wired into the flow — see the known-bugs note in AGENTS.md.
    """
    graph = StateGraph(appState)
    graph.add_node("ScraperNode", ScraperNode)
    graph.add_node("ProductHunt", ProductHunt)
    graph.add_node("DesignNode", DesignNode)
    # graph.add_node("JudgeNode", JudgeNode)
    graph.add_node("SendNode", SendNode)
    graph.add_edge(START, "ScraperNode")
    graph.add_edge(START, "ProductHunt")
    # graph.add_edge(START, "DesignNode")
    # graph.add_edge(START, "SendNode")
    graph.add_edge("ScraperNode", "DesignNode")
    graph.add_edge("ProductHunt", "DesignNode")
    # graph.add_edge("DesignNode", "JudgeNode")
    # graph.add_edge("DesignNode", "SendNode")
    # graph.add_edge("JudgeNode", "SendNode")
    # graph.add_edge("ScraperNode", END)
    # graph.add_edge("ProductHunt", END)
    graph.add_edge("DesignNode", END)
    # graph.add_edge("SendNode", END)
    return graph.compile()


agent = build_graph()


async def main():
    """Run the pipeline end-to-end with a hardcoded query string."""
    # user_input = input("Enter ur question: ").strip()
    # user_input = f"find all the videos published on 20th august 2026 from the channel having channel id: {config.YOUTUBE_CHANNEL_ID}"
    user_input = "find all the videos published on 20th august 2026."
    if user_input:
        await agent.ainvoke({"messages": [HumanMessage(content=user_input)]})


if __name__ == "__main__":
    # Print the reference time the 24h filter uses (also printed by scraper.py).
    current_time = datetime.datetime.now()
    print(current_time.strftime("%Y-%m-%d %H:%M:%S"))
    asyncio.run(main())