# wcag-audit-rete

A Claude plugin that audits web pages, and their audio and video, against
**all WCAG 2.2 success criteria** at Level A, AA or AAA, and writes a
conformance report people can act on.

Claude measures; the [ai·rete·rag](https://ai-rete-rag.com) Rete rule engine
issues every pass/fail; the report only formats. So each verdict is
reproducible and cites the rule and WCAG sentence behind it, with a decision ID
for the audit trail.

## Use

This is the Claude directory edition: it holds only instructions and data, and
Claude does every step itself with a browser tool and the ai·rete·rag MCP
server. (The edition in the
[ai-rete-rag marketplace](https://github.com/zaharajabeen13-create/ai-rete-rag-mcp)
does the same audit with helper scripts for merging facts and writing the
report.)

The plugin connects the ai·rete·rag MCP server at
`https://ai-rete-rag.com/mcp/auth`. The first time a tool is used you sign in
with Google in the browser; a free account is enough. Then ask, for example:
"Audit https://example.com for WCAG 2.2 AA."

## What it checks

- **Automatically:** page title and language, zoom lock, bypass blocks, missing
  alt text, form labels, link and control names, empty headings, target size
  (with the 2.5.8 spacing exception) and text contrast.
- **Candidates Claude then confirms:** keyboard-only access, autoplaying sound,
  moving content, label-in-name, input autocomplete, time limits.
- **By Claude in the browser:** captions, audio description and transcripts on
  every video and audio item (including YouTube/Vimeo players), keyboard pass,
  reflow at 320 px, text spacing, hover content, structure, forms, and
  consistency across pages.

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

Audit facts (counts, page URLs and evidence notes) are sent to ai-rete-rag.com
so the engine can decide; page content isn't. See the
[privacy policy](https://ai-rete-rag.com/privacy).

## License

MIT
