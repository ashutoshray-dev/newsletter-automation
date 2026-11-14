# newsletter-automation

An automated LangGraph pipeline that runs on a schedule (GitHub Actions / cron) to scrape YouTube and Product Hunt, summarize the latest AI content, format it into a "Rundown AI"-style HTML newsletter, and email it out via Brevo.

---

## Overview

```mermaid
graph LR
    S[ScraperNode YouTube] --> D[DesignNode Deep Agent]
    P[ProductHunt] --> D
    D --> E[SendNode Email]
    S -.->|appState| D
    P -.->|appState| D
    D -.->|newsletter.html| E
```

**Purpose**: Automate the hustle of keeping up-to-date with the AI world by turning YouTube videos and Product Hunt launches into a polished daily newsletter — runs automatically on a schedule, no manual trigger needed.

---

## Quick Start

```bash
# 1. Clone and enter the repo
git clone https://github.com/ashutoshray-dev/newsletter-automation.git
cd newsletter-automation

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.examples .env
# Edit .env with your API keys (see Configuration below)

# 4. Run locally (for testing)
python app.py
# or
python -m newsletter
```

> **Windows**: The code uses `npx.cmd` on Windows automatically. Run from PowerShell or CMD for best results.

> **Production**: This pipeline is designed to run automatically via GitHub Actions (or any cron service). The `main()` entry point takes an empty state and executes the full pipeline end-to-end. See [Automation / Deployment](#automation--deployment) for details.

---

## Configuration

Create a `.env` file from `.env.examples` and fill in the required keys:

| Variable | Required | Purpose |
|---|:---:|---|
| `YOUTUBE_API_KEY` | ✅ | YouTube Data API v3 key for the `zubeid-youtube-mcp-server` |
| `OPENROUTER_API_KEY` | ✅ | OpenRouter API key for the design agent (`model3`) |
| `FREE_LLM_API_KEY` | ✅ | API key for the local OpenAI-compatible endpoint (scraper extractor `model2`) |
| `BREVO_MCP` | ✅ | Brevo MCP token for email campaign creation/sending |
| `PRODUCT_HUNT_TOKEN` | ✅ | Product Hunt MCP token for fetching trending launches |
| `LANGCHAIN_API_KEY` | | LangSmith tracing (optional but recommended) |
| `LANGCHAIN_TRACING_V2` | | Set to `true` to enable LangSmith tracing |
| `LANGCHAIN_ENDPOINT` | | LangSmith endpoint (default: `https://eu.api.smith.langchain.com`) |
| `LANGCHAIN_PROJECT` | | Project name in LangSmith (default: `newsletter-automation`) |
| `OLLAMA_HOST` | | Ollama host for local `qwen2.5:3b` model (default: `http://localhost:11434`) |

### Additional Notes

- **Ollama**: The scraper uses a local `qwen2.5:3b` model via Ollama for structured extraction. Install Ollama and pull the model: `ollama pull qwen2.5:3b`
- **Local LLM Endpoint**: `model2` expects a free OpenAI-compatible endpoint at `http://127.0.0.1:31415/v1` (e.g., via LM Studio or similar)
- **MCP Servers**: Three MCP servers are configured in `newsletter/mcp.py`:
  - **YouTube** (`stdio`): `npx -y zubeid-youtube-mcp-server` — needs `YOUTUBE_API_KEY`
  - **Brevo** (`http`): `https://mcp.brevo.com/v1/brevo_email_campaign_management/mcp` — needs `BREVO_MCP`
  - **Product Hunt** (`stdio`): Local `product-hunt-mcp.exe` — needs `PRODUCT_HUNT_TOKEN`

---

## Architecture

### Pipeline Nodes

| Node | Module | Model | External Dependencies | Description |
|---|---|---|---|---|
| **ScraperNode** | `newsletter/scraper.py` | `model2` (Nemotron via local endpoint) + `model` (Ollama `qwen2.5:3b`) | YouTube MCP Server, `YOUTUBE_API_KEY` | Pulls latest videos from a hardcoded channel (`UCLKPca3kwwd-B59HNr-_lvA`), filters to last 24h, fetches descriptions, summarizes each via structured extraction |
| **ProductHunt** | `newsletter/scraper.py` | `model2` | Product Hunt MCP Server, `PRODUCT_HUNT_TOKEN` | Fetches today's top 5 trending Product Hunt launches, extracts name/tagline/url |
| **DesignNode** | `newsletter/design.py` | `model3` (OpenRouter `openrouter/free`) | `deepagents`, `FilesystemBackend`, `skills/newsletter-design` | Deep agent that builds the HTML newsletter from scraped content using the `newsletter-design` skill, saves to `output/newsletter.html` |
| **SendNode** | `newsletter/send.py` | — (tool-driven) | Brevo MCP Server, `BREVO_MCP` | Reads `output/newsletter.html`, minifies whitespace, creates & sends email campaign via Brevo to hardcoded list ID |

### State (`appState` in `newsletter/state.py`)

```python
class appState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    video_transcripts: Annotated[list[str], operator.add]
    video_id: Annotated[list[str], operator.add]
    video_url: list[str]
    video_title: list[str]
    video_thumbnail: list[str]
    post_url: list[str]
    fin_content: str
    product_name: list[str]
    product_tagline: list[str]
    product_url: list[str]
```

### Models (`newsletter/models.py`)

| Model | Backend | Use Case |
|---|---|---|
| `model` | Ollama `qwen2.5:3b` (local) | Structured extraction fallback; small model, manual prompts |
| `model2` | Local OpenAI-compatible (`http://127.0.0.1:31415/v1`, `auto` model) | Scraper's primary extractor (video IDs, transcripts, Product Hunt) |
| `model3` | OpenRouter `openrouter/free` | Deep design agent for newsletter HTML generation |

All OpenAI clients use `parallel_tool_calls: False` for sequential tool execution.

---

## Project Structure

```text
newsletter-automation/
├── app.py                      # Thin entry point: re-exports from newsletter/ + runs main()
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Test config (llm / deterministic markers)
├── .env.examples               # Environment variable template
├── .gitignore                  # Ignores .env, output/, __pycache__, etc.
├── LICENSE                     # Apache 2.0
├── AGENTS.md                   # Internal developer docs
├── README.md                   # This file
│
├── newsletter/                 # Core pipeline package
│   ├── __init__.py             # Package init + load_dotenv() + public re-exports
│   ├── __main__.py             # Enables `python -m newsletter`
│   ├── config.py               # Centralized config (channel ID, sender, subject, list IDs)
│   ├── state.py                # appState TypedDict + Pydantic schemas for extraction
│   ├── models.py               # Three model singletons (model, model2, model3)
│   ├── mcp.py                  # MultiServerMCPClient (YouTube, Brevo, Product Hunt)
│   ├── scraper.py              # ScraperNode + ProductHunt async LangGraph nodes
│   ├── design.py               # DesignNode with write-guarding filesystem backend
│   ├── send.py                 # SendNode: reads HTML, creates/sends Brevo campaign
│   └── graph.py                # build_graph() + main() entry point
│
├── skills/
│   └── newsletter-design/      # The design skill (crown jewel)
│       ├── SKILL.md            # Full spec: format, voice, HTML construction rules
│       ├── assets/
│       │   └── template.html   # Email-safe table-based template with {{TOKENS}}
│       └── references/
│           ├── format-example.md      # Dissected real issue — match this rhythm
│           └── email-html-constraints.md  # Hard rules for email HTML (Outlook-safe)
│
├── output/                     # Gitignored — holds latest newsletter.html only
└── evals/                      # Test fixtures (pytest -m "not llm" for offline)
```

---

## The Design Skill

The `skills/newsletter-design/` directory is the **source of truth** for the newsletter format. Key documents:

1. **`SKILL.md`** — Complete specification:
   - How to pick the top 3 stories (newsworthiness ranking, exactly 3 full treatments)
   - Section-by-section format: Greeting → "In today's rundown" → TOP 3 (Rundown/Details/Why it matters) → QUICK HITS (Community/Trending Tools/Everything else in AI) → Sign-off
   - Voice notes: confident, playful, specific numbers, bold lead-ins
   - HTML building rules: start from `template.html`, save to `output/newsletter.html`

2. **`assets/template.html`** — Email-safe, table-based, inline-styles template with token placeholders (`{{STORY_HEADLINE}}`, `{{STORY_THUMBNAIL_URL}}`, etc.)

3. **`references/format-example.md`** — A fully dissected real issue showing the exact rhythm and structure to match.

4. **`references/email-html-constraints.md`** — Non-negotiable rules for Outlook/Gmail compatibility (tables only, inline styles, system fonts, bulletproof buttons, no external assets).

**When working on the newsletter format**, always start from these files — don't reinvent the layout.

---

## Running the Pipeline

### Basic Run

```bash
python app.py
# or
python -m newsletter
```

This runs the compiled LangGraph end-to-end with a hardcoded query:

```text
"find all the videos published on 20th august 2026."
```

### Graph Structure

The pipeline runs as a 4-node LangGraph flow:

```mermaid
graph LR
    START --> S[ScraperNode]
    START --> P[ProductHunt]
    S --> D[DesignNode]
    P --> D
    D --> E[SendNode]
    E --> END
```

Or in code (`newsletter/graph.py`):

```python
START → ScraperNode → DesignNode → SendNode → END
START → ProductHunt → DesignNode
```

Both `ScraperNode` (YouTube) and `ProductHunt` run in parallel from `START`, feeding into `DesignNode`, which then flows to `SendNode` and `END`.

---

## Development

### Install in Editable Mode

```bash
pip install -e .
```

### Run Tests

```bash
# Offline deterministic tests only (fast, no network)
pytest -m "not llm"

# Full suite including LLM-judge metrics (slow, needs OPENROUTER_API_KEY)
pytest
```

Test markers (from `pytest.ini`):

- `deterministic` — pure offline, no model, no network
- `llm` — needs OpenRouter LLM judge (slow, networked)

### Key Entry Points

| Command | Description |
|---|---|
| `python app.py` | Run full pipeline (current wiring) |
| `python -m newsletter` | Same as above via package entry |
| `pytest -m "not llm"` | Fast offline test suite |

---

## Automation / Deployment

This pipeline is designed to run automatically on a schedule (e.g., GitHub Actions cron, cron job, or any scheduler). The `main()` entry point accepts an empty state and executes the full pipeline end-to-end.

**GitHub Actions**: Add a workflow (e.g., `.github/workflows/newsletter.yml`) with a `schedule` trigger and the required secrets. See the [GitHub Actions documentation](https://docs.github.com/en/actions) for details.

**Other schedulers**: Any service that can run `python -m newsletter` with the environment variables set will work (cron, systemd timers, AWS EventBridge, etc.).

---

## Hardcoded Values (Should Be Config)

The following are currently hardcoded in the codebase and should be moved to config/env:

| Value | Location | Suggested Config |
|---|---|---|
| YouTube Channel ID `UCLKPca3kwwd-B59HNr-_lvA` | `newsletter/config.py` | `YOUTUBE_CHANNEL_ID` (already in config but used directly) |
| Sender name `PersonalLabs` | `newsletter/config.py` | `SENDER_NAME` |
| Sender email `krupque@gmail.com` | `newsletter/config.py` | `SENDER_EMAIL` |
| Campaign subject `"Today's AI Insights"` | `newsletter/config.py` | `CAMPAIGN_SUBJECT` |
| Brevo list IDs `[2]` | `newsletter/config.py` | `MAIL_LIST_IDS` |
| Main query string | `newsletter/graph.py:80` | CLI arg or env var |

---

## Email HTML Output

The newsletter produces a single file: **`output/newsletter.html`**

- **Self-contained**: All styles inlined, no external CSS/JS
- **Email-safe**: Table-based layout, Outlook-compatible, 640px max width
- **Template-driven**: Built from `skills/newsletter-design/assets/template.html`
- **Tokens replaced**: `{{STORY_HEADLINE}}`, `{{STORY_THUMBNAIL_URL}}`, `{{STORY_RUNDOWN_TEXT}}`, etc.
- **Gitignored**: `output/` is not committed — always holds the *latest* issue only

To preview, open `output/newsletter.html` in a browser. To send, paste the HTML into your ESP's code view (Beehiiv, Mailchimp, Substack, Brevo, etc.).

---

## License

Apache License 2.0 — see [LICENSE](LICENSE) for details.

---

## Author

**Ashutosh Ray** (`ashutoshray-dev` on GitHub)  
Repository: <https://github.com/ashutoshray-dev/newsletter-automation.git>  
Newsletter byline: "Ashutosh — the human behind PersonalLabs.ai"