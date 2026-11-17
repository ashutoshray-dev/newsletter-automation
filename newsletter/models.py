"""Model singletons used across the pipeline.

Three backends, each with a distinct job:

* ``model``  — Ollama ``qwen2.5:3b`` (local). Used for structured extraction
  where a small model can't do structured output over big context, hence the
  manual extraction prompts rather than a response_format.
* ``model2`` — OpenAI-compatible endpoint at ``http://127.0.0.1:31415/v1``
  (FREE_LLM_API_KEY), slug ``nvidia/nemotron-3-super-120b-a12b:free``.
  The scraper's extractor model.
* ``model3`` — OpenRouter ``openrouter/free`` (OPENROUTER_API_KEY). The deep
  design agent's model.

``parallel_tool_calls: False`` is set on the OpenAI clients — the scraper and
design nodes issue tool calls sequentially and rely on that.
"""

import os

from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

# Local Ollama model — structured extraction via manual prompts.
model = ChatOllama(model="qwen2.5:3b", temperature=0)

# Free OpenAI-compatible endpoint (nemotron slug). The scraper's extractor.
model2 = ChatOpenAI(
    # model="nvidia/nemotron-3-super-120b-a12b:free",
    model="auto",
    openai_api_key=os.environ.get("FREE_LLM_API_KEY"),
    openai_api_base="http://127.0.0.1:31415/v1",
    temperature=0,
    max_retries=5,
    request_timeout=90,
    model_kwargs={
        "parallel_tool_calls": False,
    },
)

# OpenRouter free-tier model — the deep design agent.
model3 = ChatOpenAI(
    model="openrouter/free",
    openai_api_key=os.environ.get("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0,
    max_retries=5,
    request_timeout=30,
    model_kwargs={
        "parallel_tool_calls": False,
    },
    extra_body={
        "models": [
            "openai/gpt-oss-20b:free",
        ]
    },
)