"""Thin entry point for the newsletter pipeline.

Everything lives in the ``newsletter`` package now (state, config, models,
MCP client, nodes, graph). This module just re-exports the public surface so
existing ``from app import ...`` call sites keep working unchanged, then runs
``main()`` when executed directly.
"""

from newsletter.graph import agent, build_graph, main  # noqa: F401
from newsletter.scraper import ProductHunt, ScraperNode  # noqa: F401
from newsletter.design import DesignNode  # noqa: F401
from newsletter.send import SendNode  # noqa: F401
from newsletter.state import appState, product_info, transcript_url, video_id  # noqa: F401
from newsletter.models import model, model2, model3  # noqa: F401
from newsletter.mcp import client  # noqa: F401
from newsletter import config  # noqa: F401
import asyncio


if __name__ == "__main__":
    asyncio.run(main())