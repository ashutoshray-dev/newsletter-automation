"""The single ``MultiServerMCPClient`` backing the pipeline.

Three MCP servers are configured:

* ``youtube`` — the zubeid-youtube-mcp-server (stdio). Pulls channel videos and
  per-video descriptions. Needs ``YOUTUBE_API_KEY``.
* ``brevo`` — the Brevo email-campaign management server (HTTP). Used by
  SendNode to create + send campaigns. Needs ``BREVO_MCP``.
* ``product-hunt`` — a local Product Hunt MCP server (stdio). Used by
  ProductHunt to pull today's launches. Needs ``PRODUCT_HUNT_TOKEN``.

Tools are fetched per-node with ``await client.get_tools()`` rather than once
at import time, so a node that doesn't need a server doesn't pay for it.
"""

import os
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient(
    {
        "youtube": {
            "command": "npx.cmd" if sys.platform == "win32" else "npx",
            "args": ["-y", "zubeid-youtube-mcp-server"],
            "transport": "stdio",
            # Only pass the key the YouTube server actually needs. Spreading
            # **os.environ here leaks every other credential (BREVO_MCP,
            # PRODUCT_HUNT_TOKEN, ...) into the subprocess, and the YouTube
            # server scans the environment for an API key — so it happily picks
            # up the Brevo token as a YouTube key and refuses to start.
            "env": {
                "YOUTUBE_API_KEY": os.getenv("YOUTUBE_API_KEY", ""),
            },
        },
        "brevo": {
            "url": "https://mcp.brevo.com/v1/brevo_email_campaign_management/mcp",
            "transport": "http",
            "headers": {
                "Authorization": f"Bearer {os.getenv('BREVO_MCP', '')}"
            },
        },
        "product-hunt": {
            "command": "E:\\agentic_workflows\\.venv\\Scripts\\product-hunt-mcp.exe",
            "env": {
                # **os.environ,
                "PRODUCT_HUNT_TOKEN": os.getenv("PRODUCT_HUNT_TOKEN", ""),
            },
            "transport": "stdio",
            "args": [],
        },
    }
)