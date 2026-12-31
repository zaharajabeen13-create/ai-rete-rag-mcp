# wcag-audit-rete

A Claude plugin that audits web pages, and their audio and video, against
**all WCAG 2.2 success criteria** at Level A, AA or AAA, and writes a
conformance report people can act on.

Claude measures; the [ai·rete·rag](https://ai-rete-rag.com) Rete rule engine
issues every pass/fail; the report only formats. So each verdict is
reproducible and cites the rule and WCAG sentence behind it, with a decision ID
for the audit trail.

## Getting started

The plugin connects the ai·rete·rag MCP server at
`https://ai-rete-rag.com/mcp/auth`. The first time a tool is used you sign in
with Google in the browser; a free account is enough. Then ask, for example:
"Audit https://example.com for WCAG 2.2 AA."

The report scripts need Python 3.10 or later. Rebuilding the rules needs the
PyYAML package, and scanning local HTML files needs Playwright.

## What it checks

- **Automatically:** page title and language, zoom lock, bypass blocks, missing
  alt text, form labels, names of form fields, links and controls, empty
  headings, target size (with the 2.5.8 spacing exception) and text contrast,
  placeholders included.
- **Candidates Claude then confirms:** keyboard-only access, autoplaying sound,
  moving content, label-in-name, input autocomplete, time limits.
- **By Claude in the browser:** captions, audio description and transcripts on
  every video and audio item (including YouTube/Vimeo players), keyboard pass,
  200% zoom, reflow at 320 px, text spacing, hover content, structure, whether
  titles and links say what they are for, forms, and consistency across pages.

Claude first opens each dialog, form, menu and tab on a page, so what sits
behind a button is checked too.

An audit is **complete** only when every success criterion at the target level
has a value. Anything not checked is listed as *not tested*, and the engine
can't return *conforms* until nothing is.

## What it is not

- Not a certification or legal opinion, and not a substitute for testing with
  screen readers and disabled users.
- WCAG only: EN 301 549, Section 508 and the ADA include requirements beyond
  WCAG that this plugin doesn't audit.

## AI models

Two AI models take part in an audit, and only one of them is yours:

- **Claude, in your own session,** runs this skill: it opens the pages, measures
  them and writes the report.
- **Every pass/fail verdict** comes from the ai·rete·rag Rete rule engine, which
  applies fixed rules and is not an AI model.
- **The plain-language explanation** attached to each verdict (the report's
  "Why" section) is written by a second AI model: **Anthropic's Claude, called
  through the Anthropic API by the ai·rete·rag service** (ai-rete-rag.com, run by
  Zahara Jabeen). It receives the audit facts and the WCAG policy text and
  explains the verdict; it can't change the verdict.

## Data

Audit facts (counts, page addresses and short evidence notes) are sent to
ai-rete-rag.com so the engine can decide; the pages themselves aren't.

Your ai·rete·rag account keeps:

- **Each audit decision,** so a report can be traced later.
- **The rules and policy text,** in a domain named `wcag`. Claude saves them when
  they are missing or out of date, and they replace the rules in that domain.

Claude deletes a domain only if your plan's limit blocks that save and you
choose which one to remove. See the
[privacy policy](https://ai-rete-rag.com/privacy).

## License

MIT
