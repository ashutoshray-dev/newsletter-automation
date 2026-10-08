"""Shared pytest wiring for the newsletter-automation eval suite.

Imported automatically by pytest for every test under evals/.  Nothing here
makes a test pass or fail -- it only makes the suite runnable: a UTF-8 stdout
wrapper (deepeval's console report is emoji-rich and blows up under cp1252),
.env loading so the LLM judge has its API key, a shared OpenRouterModel,
a fixture loader, and a self-check.
"""
from __future__ import annotations

import io
import json
import os
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. UTF-8 stdout -- must run before anything deepeval prints.
# ---------------------------------------------------------------------------
if sys.platform == "win32" and not isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True
    )
    sys.stderr = io.TextIOWrapper(
        sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True
    )

# ---------------------------------------------------------------------------
# 2. .env -- the LLM judge needs OPENROUTER_API_KEY.
# ---------------------------------------------------------------------------
from dotenv import load_dotenv

_REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_REPO_ROOT / ".env")

# ---------------------------------------------------------------------------
# 3. Shared LLM judge -- built lazily and cached.
# ---------------------------------------------------------------------------
def get_judge_model():
    """Return a cached OpenRouterModel; raise if no API key is configured."""
    global _JUDGE_MODEL
    if _JUDGE_MODEL is not None:
        return _JUDGE_MODEL

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set -- the LLM-judge metrics cannot run. "
            "Load it in .env or run only the offline suite: "
            "pytest evals/ -m 'not llm'"
        )

    from deepeval.models import OpenRouterModel

    _JUDGE_MODEL = OpenRouterModel(
        model="nvidia/nemotron-3.5-lightning:free",
        api_key=api_key,
        temperature=0,
    )
    return _JUDGE_MODEL


_JUDGE_MODEL = None

# ---------------------------------------------------------------------------
# 4. Fixture loader -- evals/fixtures/<component>/<name>.json -> dict
# ---------------------------------------------------------------------------
FIXTURES_DIR = _REPO_ROOT / "evals" / "fixtures"


def load_fixture(component: str, name: str) -> dict:
    """Load and return a fixture JSON file as a dict.

    component is one of: scraper, product_hunt, design, send.
    name is the fixture stem -- 'channels_listVideos' reads
    evals/fixtures/scraper/channels_listVideos.json
    """
    path = FIXTURES_DIR / component / f"{name}.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"fixture not found: {path} "
            f"(create it under evals/fixtures/{component}/)"
        )
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)

# ---------------------------------------------------------------------------
# 5. Self-check -- fails loudly at import time, not mid-run.
# ---------------------------------------------------------------------------
# pytest markers (llm / deterministic) are declared in pytest.ini, not here --
# pytest.ini is the canonical home, and the ini alone is enough to silence
# UnknownMarkWarning.  No pytest_configure hook is needed.
assert callable(get_judge_model), "get_judge_model must be callable"
assert callable(load_fixture), "load_fixture must be callable"
FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
assert FIXTURES_DIR.is_dir(), "fixtures directory must exist"