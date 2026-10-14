"""newsletter — the multi-module package backing the single-file app.

The pipeline lives here now (state, config, models, MCP client, nodes,
graph). ``app.py`` is a thin entry point that re-exports from this package
so existing ``from app import ...`` call sites keep working.
"""

__all__ = []