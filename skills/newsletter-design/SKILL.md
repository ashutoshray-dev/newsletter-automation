---
name: newsletter-design
description: Turns raw AI/tech news content (headlines, summaries, links, a reader story, tool mentions) into a "Rundown AI"-style daily newsletter for PersonalLabs.ai — greeting, "In today's rundown" bullet list, a curated TOP 3 THIS ISSUE section (Rundown / details / why it matters), a QUICK HITS section with an "Everything else in AI" roundup of every other story, trending tools, quick links, and sign-off — rendered as a single self-contained, email-ready HTML file the way a real newsletter tool (Beehiiv, Mailchimp, Substack) would produce one. Use this whenever the user pastes in newsletter source material and asks to draft, format, build, or design a newsletter/digest/issue/rundown, or references "The Rundown," a "daily AI newsletter," or PersonalLabs.ai. Trigger even if they only paste raw content and say something like "turn this into today's issue" or "make this into a newsletter" without naming the format explicitly.
---
 
# Rundown-Style Newsletter (PersonalLabs.ai)
 
Turn a batch of raw content — news items, a sponsor blurb, a reader story, tool mentions, quick links — into a newsletter that follows the specific "Rundown AI" format: a recognizable daily-AI-newsletter structure with a casual-but-informed voice, short scannable sections, and a "Why it matters" beat after every major story. Produce a single deliverable: **the finished HTML file**, built from `/skills/newsletter-design/assets/template.html`, saved to disk and presented to the user — this is what actually gets pasted into the sending platform. Don't narrate a separate drafting step or describe the content in plain prose first; go straight to building the HTML and let the rendered newsletter speak for itself. A short conversational note (what you picked for the top 3 and why) after presenting the file is fine — a parallel text draft of the newsletter itself is not.
 
## Choosing the top 3
 
Before touching the template, triage every story in the user's source material:
 
1. **Rank all stories** by genuine newsworthiness — scale of the development, how directly it affects builders/practitioners, how much concrete detail (numbers, launches, funding, benchmarks) the source material actually gives you to work with. A story with no real substance behind it shouldn't beat one with specifics, even if it sounds bigger.
2. **Select exactly the best 3** for full treatment. These are the only stories that get a headline block with The Rundown / The details / Why it matters, and the only ones that appear in the "In today's rundown" teaser list and the TOP 3 THIS ISSUE section.
3. **Everything that isn't in the top 3 goes into "Everything else in AI"** (see below) as a one-line item, not a shortened story block. Don't invent a middle tier — a story is either one of the three full treatments or a one-liner, nothing in between.
4. If the source material has fewer than 3 substantive stories, use however many genuinely qualify rather than padding with thin ones — but still route every leftover item (even minor ones) into "Everything else in AI" so nothing supplied by the user is dropped from the issue.
5. A sponsor blurb, if supplied, is not one of the three stories — it runs as its own sponsored block alongside them (see "Interleave sponsored blocks" below).

## The format, section by section
 
Study `/skills/newsletter-design/references/format-example.md` for a full worked example (a real issue, dissected) before writing — matching the *rhythm* of this format (short paragraphs, specific numbers, one bolded lead-in per paragraph) matters as much as hitting every section.
 
**1. Greeting + teaser**
`**Good morning, and welcome to our readers community.**` followed by one sentence teasing the single best story of the three, then a second sentence adding a specific detail or number from it. If the user hasn't given a reader name/count, use a sensible placeholder and flag it as a placeholder rather than inventing a fake number.
 
**2. "In today's [topic] rundown:"**
A bolded lead-in followed by a flat bullet list of exactly the 3 chosen headline titles (no descriptions) — these are the exact headlines used in the TOP 3 section below, in the same order.
 
**3. TOP 3 THIS ISSUE**
A section divider (renders as a dark bar in HTML), then one block per chosen story — exactly 3 (or fewer only if the source material genuinely doesn't supply 3), each with:
- **Eyebrow**: the source/company name in caps, small text above the headline (e.g. `OPENAI`, `PERPLEXITY`). For a sponsored slot use `TOGETHER WITH [SPONSOR]` or `PRESENTED BY [SPONSOR]`.
- **Headline**: one relevant emoji + a bold, punchy headline (often a pun or wordplay), which links to the source.
- **Thumbnail**: mandatory for every video story. Render the video's thumbnail image directly under the headline, linking the image itself to the video URL, with a one-line `Image source: YouTube` caption beneath it. The thumbnail URL is supplied alongside the story — never omit it, never substitute a placeholder. If the source material genuinely has no image for a story (a non-video story, or a broken/missing thumbnail URL), only then may you omit the image block, and you must say so explicitly in your conversational note.
- **The Rundown:** one to two sentences summarizing what happened, written like a person catching a friend up — not a press release. Hyperlink the verb (`published`, `launched`, `announced`) rather than a generic "here" or "source" link.
- **The details:** a bullet list, 3–4 bullets, each one factual and specific — include real numbers, dollar amounts, percentages, or dates whenever the source material has them. Don't pad with vague bullets to hit a count.
- **Why it matters:** one to two sentences of analysis/context — this is the "so what," not a restatement of the details. Sponsored blocks skip this and instead end with a bolded CTA line (`_[Get the guide](url)_.`).

Interleave a sponsored block naturally alongside the 3 organic stories if one is supplied (don't stack it awkwardly at the end) — that's how the real format reads. The sponsor slot doesn't displace one of the three organic picks.
 
**4. QUICK HITS**
A second section divider, then lighter-weight items:
- **Community/reader spotlight** (if source material includes one): a short intro line, then the story told close to verbatim in the contributor's voice, in 3–5 short paragraphs, closing with a link to "the full workflow" and a call for readers to submit their own.
- **Trending tools**: a bulleted list, each bullet an emoji + linked tool name + a one-line description of what it does. Mark sponsored listings with `*Sponsored Listing` under the list.
- **"Everything else in AI"**: a flat list of one-liners covering every story from the source material that didn't make the top 3 — this is where the rest of the day's news lives, not an afterthought section. Each line starts with a **bolded company/org name**, a hyperlinked past-tense verb (`rolled out`, `introduced`, `launched`, `is reportedly preparing`), and the rest of the sentence — fast-scan wire-copy style, one sentence each, no "why it matters." Include one row per leftover story; don't trim the list down to a token few if the user supplied more.
- **Highlights / quick links**: a short bulleted list linking out to related content (past issues, guides, events) with a one-line label each.

**5. Sign-off**
`See you soon,` followed by an italicized byline naming the (fictional-if-unspecified) team, e.g. `_[Names] — the humans behind PersonalLabs.ai_`.
 
## Voice notes
 
- Confident and a little playful, never breathless. Understated humor in headlines ("brings the heat" for a chip called Jalapeño) is on-brand; forced exclamation points are not.
- Every claim should trace back to something in the user's source material — don't invent statistics, quotes, or company statements. If a section (e.g. reader spotlight, trending tools) has no source material to draw from, either omit it or clearly mark placeholder content rather than fabricating it.
- Bold the first few words of most paragraphs as a lead-in label (`**The Rundown:**`, `**Why it matters:**`, `**The details:**`) — this is a structural signature of the format, not optional styling.

## Building the HTML
 
1. Read `/skills/newsletter-design/references/email-html-constraints.md` first — table-based layout and inline styles are load-bearing for this format, not a nice-to-have, since the output has to survive Outlook/Gmail rendering.
2. Start from `/skills/newsletter-design/assets/template.html`. It already has: the masthead bar (brand name only — no date or issue-number field, don't add one back in), the greeting block, the bulleted "today's rundown" list, a reusable story block (eyebrow / headline+emoji / image / Rundown / details / why-it-matters) reserved for the top 3, a reusable sponsored block, the QUICK HITS divider, a reusable "everything else in AI" one-liner row, and the footer. Duplicate the story block up to 3 times for the chosen stories and the one-liner row once per leftover story — don't invent a fixed count for the one-liners.
3. The template's visual identity — a warm ink (`#1C1A2E`) masthead and section dividers, cream (`#F7F3EC`/`#FFFDF9`) backgrounds and cards, a hairline `#E9E1D0` card border, burnt-amber (`#B8501E`/`#D9812F`) links and accents, and a serif (Georgia) + system-sans font pairing for headlines vs. body — is deliberately its own identity, not a copy of any specific existing newsletter's black/blue palette. Keep it consistent issue to issue so PersonalLabs.ai reads as one recognizable publication; don't redesign the palette per request, and don't drift it back toward a generic dark-mode/blue-accent AI-newsletter look.
4. The newsletter name is always **PersonalLabs.ai** — it's hardcoded into the template's masthead and footer. Don't add a date, issue number, or timestamp anywhere near the top of the newsletter; the masthead shows only the brand name.
5. Swap in real images/links from the user's source material where given. For video stories, the thumbnail URL is passed as `{{STORY_THUMBNAIL_URL}}` and is mandatory — the template expects it directly under the headline with `Image source: YouTube`. Do not omit it unless the thumbnail is genuinely missing; if so, note that explicitly.
6. **Save the finished file to `output/newsletter.html` (relative to the working root).** This is a required deliverable — after building the HTML, write the complete file to disk at `output/newsletter.html`. If a file already exists at that path, overwrite it — this path always holds the current/latest issue, not a running history of past issues. Use the filesystem backend available to you to write the file; do not leave the newsletter only in your response text. Present the file to the user and tell them plainly that the HTML is meant to be pasted into their sending platform's HTML/code view (Beehiiv, Mailchimp, Substack, etc.), not sent as a raw attachment.

## When the ask is smaller
 
If the user just wants one story block rewritten, wants to swap in new content for an existing issue, or is iterating on a single section, edit `output/newsletter.html` directly rather than regenerating the whole newsletter — `view` the existing file first so the edit matches the existing structure and tokens instead of drifting from them. Re-save to the same `output/newsletter.html` path.
