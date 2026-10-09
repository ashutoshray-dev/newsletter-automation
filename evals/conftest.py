"""
Shared test configuration for newsletter-automation evals.

This module provides:
- EVAL_MODEL: Single OpenRouter model instance for all LLM-based tests
- load_fixture: Utility to load canned MCP JSON responses
- make_dataset: Builder for EvaluationDataset from golden dicts
- make_llm_test_case: Factory for LLMTestCase objects
- UTF-8 stdout wrapper for Windows compatibility
"""

import os
import sys
import io
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables before any other imports
load_dotenv()

# UTF-8 stdout wrapper for Windows compatibility
# deepeval's emoji-rich console reports render correctly on Windows
# without this, cp1252 terminals would raise UnicodeEncodeError.
#
# Skip when running under pytest — pytest manages its own stdout capture and
# replacing sys.stdout breaks its teardown on Windows.
if sys.platform == "win32" and "pytest" not in sys.modules:
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    except Exception:
        pass

from deepeval.dataset import Golden, EvaluationDataset
from deepeval.test_case import LLMTestCase, ToolCall
from deepeval.models import OpenRouterModel

# Single eval model instance - import this in all test files
# Never construct a fresh OpenRouterModel inside a test file
EVAL_MODEL = OpenRouterModel(
    model="nvidia/nemotron-3.5-lightning:free",
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

# Path to fixtures directory
FIXTURES_DIR = Path(__file__).parent / "fixtures"


def load_fixture(rel_path: str) -> dict | list[dict]:
    """Load a canned MCP JSON response from evals/fixtures/<rel_path>.

    Args:
        rel_path: Relative path within the fixtures directory

    Returns:
        Parsed JSON. A single fixture file is a dict; a multi-case fixture
        (e.g. ``videos_getVideo.json``) is a list of such dicts, one per case.

    Each fixture case has the shape:
    - input: Tool arguments that would be passed to the MCP tool
    - response: Raw result[0]["text"] string from the tool
    - expected: Ground-truth parsed output
    """
    with open(FIXTURES_DIR / rel_path, "r", encoding="utf-8") as f:
        return json.load(f)


def make_dataset(goldens: list[dict]) -> EvaluationDataset:
    """Build an EvaluationDataset from a list of golden dicts.

    Args:
        goldens: List of dictionaries with keys:
            - input: str, the test input
            - expected_output: str, what we expect
            - retrieval_context: list[str] | None, raw MCP responses
            - tools_called: list[ToolCall] | None, what agent actually did
            - expected_tools: list[ToolCall] | None, what agent should do

    Returns:
        EvaluationDataset ready for evals_iterator pattern
    """
    return EvaluationDataset(
        goldens=[Golden(**g) for g in goldens]
    )


def make_llm_test_case(
    input: str,
    actual_output: str,
    expected_output: str | None = None,
    retrieval_context: list[str] | None = None,
    tools_called: list[ToolCall] | None = None,
    expected_tools: list[ToolCall] | None = None,
) -> LLMTestCase:
    """Factory for creating LLMTestCase objects for testing.

    Args:
        input: The input given to the agent
        actual_output: What the agent actually produced
        expected_output: Ground truth for comparison
        retrieval_context: Raw MCP tool response texts (source for grounded output)
        tools_called: What tools the agent actually invoked
        expected_tools: What tools the agent should have invoked

    Returns:
        LLMTestCase ready for assert_test
    """
    return LLMTestCase(
        input=input,
        actual_output=actual_output,
        expected_output=expected_output,
        context=retrieval_context,
        retrieval_context=retrieval_context,
        tools_called=tools_called,
        expected_tools=expected_tools,
    )