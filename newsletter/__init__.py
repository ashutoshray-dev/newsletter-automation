"""newsletter — the multi-module package backing the single-file app.

The pipeline lives here now (state, config, models, MCP client, nodes,
graph). ``app.py`` is a thin entry point that re-exports from this package
so existing ``from app import ...`` call sites keep working.

During the migration the re-exports are added incrementally as each module
is extracted, and finalised once the whole package is in place. The package
imports cleanly with just this docstring at any intermediate step.
"""

# Re-export the pipeline's public surface so existing ``from app import ...``
# call sites (evals, scratch scripts) keep working unchanged. Added as each
# module is extracted; finalised in the last step.
from newsletter.state import appState, transcript_url, video_id, product_info  # noqa: F401
from newsletter.config import (  # noqa: F401
    YOUTUBE_CHANNEL_ID,
    SENDER_NAME,
    SENDER_EMAIL,
    CAMPAIGN_SUBJECT,
    MAIL_LIST_IDS,
    DEFAULT_REFERENCE_TIME,
)
from newsletter.models import model, model2, model3
from newsletter.mcp import client

__all__ = [
    "appState",
    "transcript_url",
    "video_id",
    "product_info",
    "YOUTUBE_CHANNEL_ID",
    "SENDER_NAME",
    "SENDER_EMAIL",
    "CAMPAIGN_SUBJECT",
    "MAIL_LIST_IDS",
    "DEFAULT_REFERENCE_TIME",
    "model",
    "model2",
    "model3",
    "client",
]