# AGENTS.md

newsletter-automation — a LangGraph multi-agent pipeline that scrapes YouTube, summarizes
the latest videos, formats them into a "Rundown AI"-style newsletter, and emails it out.

## Quick start

```bash
# install deps (already present in this env)
pip install -e .   # or just run; deps are preinstalled

# required env vars (in .env, gitignored)
cp .env.example .env   # if it exists; otherwise set:
#   YOUTUBE_API_KEY=...        # for the YouTube MCP server
#   OPENROUTER_API_KEY=...     # for the design agent model
#   OLLAMA_HOST / OLLAMA models # local qwen2.5:3b extraction

python app.py
```

`app.py` runs end-to-end via `asyncio.run(main())`. There is no server, no CLI flags, no tests.

## Architecture

A 3-node LangGraph `StateGraph` over `appState`:

```
ScraperNode → DesignNode → SendNode → END
```

| Node | What it does | Model | External deps |
|---|---|---|---|
| `ScraperNode` | Pulls latest videos from a hardcoded YouTube channel via the `zubeid-youtube-mcp-server` MCP server; filters to videos published within 24h; fetches each video's description and summarizes it | Ollama `qwen2.5:3b` (structured output) | YouTube MCP (`npx -y zubeid-youtube-mcp-server`), `YOUTUBE_API_KEY` |
| `DesignNode` | A LangChain `create_deep_agent` pointed at the `skills/newsletter-design` skill. Turns scraped content into the finished HTML newsletter, saved to `output/newsletter.html` | OpenRouter `openrouter/free` | `deepagents`, `FilesystemBackend` |
| `SendNode` | Reads `output/newsletter.html`, minifies whitespace, creates + sends an email campaign via MCP email tools (`create_email_campaign`, `send_email_campaign_now`) to a hardcoded recipient list | none (tool-driven) | email MCP server |

### State (`appState`, in `app.py:33`)

`messages` (annotated with `add_messages`), plus `video_transcripts`, `video_id`, `video_url`, `video_title`, `thumbnail` (all `operator.add` lists), `post_url`, and `fin_content` (str).

### MCP servers

Defined inline in `app.py:56` as a `MultiServerMCPClient`. Only the YouTube server is configured. Tools are fetched with `await client.get_tools()` inside each node that needs them.

## Key files

- **`app.py`** — the whole pipeline: state, MCP client, models, the 3 nodes, graph build + execution. Heavily hardcoded config (see below).
- **`skills/newsletter-design/SKILL.md`** — the design spec: how to pick the top 3 stories, the Rundown/details/why-it-matters block structure, QUICK HITS, "Everything else in AI" one-liners, voice notes. This is the source of truth for what the newsletter should look like.
- **`skills/newsletter-design/assets/template.html`** — the pre-built, email-safe HTML template (table-based, inline styles, Outlook-compatible). Token placeholders like `{{STORY_HEADLINE}}`.
- **`skills/newsletter-design/references/format-example.md`** — a fully dissected real issue; match its rhythm.
- **`skills/newsletter-design/references/email-html-constraints.md`** — hard rules for email HTML (tables only, inline styles, no external CSS/JS, system fonts, bulletproof buttons).
- **`README.md`** — one line. `LICENSE` — MIT.
- **`.gitignore`** — standard Python ignores plus `.env`, `output/`.

## Conventions & gotchas

- **Hardcoded values that should probably be config**: YouTube channel ID `UCLKPca3kwwd-B59HNr-_lvA`, recipient emails, sender `krupque@gmail.com` / `PersonalLabs`, newsletter subject `"Today's AI Insights"`, the `main()` query string. All in `app.py`.
- **Two model backends**: Ollama (local, for structured extraction — small model can't do structured output over big context, hence the manual extraction prompt) and OpenRouter (for the deep design agent). `parallel_tool_calls: False` is set on the OpenAI client.
- **The design skill is the crown jewel.** When asked to design/build/format a newsletter, follow `skills/newsletter-design/SKILL.md` — start from `assets/template.html`, save to `output/newsletter.html`, don't narrate a text draft first.
- **Email HTML is load-bearing, not cosmetic.** The template is table-based with inline styles because the output must survive Outlook/Gmail. Extend the template; don't rewrite layout from scratch.
- **The `output/` directory is gitignored** and always holds the *latest* issue, not a history.
- **Windows note**: `app.py` uses `npx.cmd` on win32 (`sys.platform == "win32"`). The Bash tool here is Git Bash (POSIX); prefer running the app via PowerShell or `python app.py` from the repo root.
- **Working tree currently dirty** (uncommitted changes to `skills/newsletter-design/SKILL.md`, `template.html`, `format-example.md`) — the design spec is actively being refined.

## Project context

- Owner/author: `ashutoshray-dev` (git), "Ashutosh" in the newsletter byline.
- Repo: `https://github.com/ashutoshray-dev/newsletter-automation.git`
- Purpose: "automating the hustle of keeping up-to-date with the ai world."