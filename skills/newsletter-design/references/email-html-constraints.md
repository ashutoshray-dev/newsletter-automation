# Email HTML constraints

Email clients are not browsers. Breaking these rules is the difference between the newsletter looking right and looking broken for a large share of recipients (Outlook desktop especially, which renders with Word's HTML engine).

- **Table-based layout only.** Use nested `<table role="none">` elements with `cellpadding`/`cellspacing`/`border="0"` for structure, not `<div>` + flexbox/grid. Outlook ignores most modern CSS layout.
- **Inline styles, always.** Every element that needs styling gets a `style="..."` attribute directly on it. A `<style>` block in `<head>` is fine as a *progressive enhancement* (Gmail/Apple Mail honor it) but never put anything load-bearing there — assume it will be stripped.
- **Explicit widths in px**, not `%` or `vw`, on table cells that need a fixed size. Max content-column width 600–640px, centered with an outer full-width wrapper table.
- **No external stylesheets, no JS, no video/audio embeds, no CSS animations.** Images only, referenced by absolute URL, each with an explicit `width`/`height` and `alt` text (images are blocked by default in most clients until the user allows them, so the layout has to hold up with images off).
- **System font stacks with fallbacks** — e.g. `'Helvetica Neue', Helvetica, Arial, sans-serif`. Don't rely on a single custom font family; Outlook will fall back to Times New Roman if there's no safe fallback in the stack.
- **Background colors on `<td>` via both `bgcolor="#RRGGBB"` attribute and `style="background-color:#RRGGBB"`** — some clients only honor one or the other.
- **Buttons/CTAs as a styled `<table>`+`<a>` pair (bulletproof button pattern)**, not a plain `<a>` with padding — padding on anchor tags is unreliable in Outlook.
- **Keep the whole thing as one `.html` file** with everything inlined — no relative asset paths, since the file will be copied into a sending platform's code editor, not hosted as-is.

`assets/template.html` already follows all of the above — extend it rather than writing layout from scratch.
