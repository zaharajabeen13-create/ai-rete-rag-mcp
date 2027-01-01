---
name: wcag-audit-rete
description: Audit a web app or site against all WCAG 2.2 success criteria (Level A, AA or AAA, asked each time) including its audio and video — captions, transcripts, audio description, autoplaying sound — and produce a WCAG conformance report whose verdicts come from the ai-rete-rag.com rule engine (domain `wcag`). Also saves or updates the WCAG rules in the ai-rete-rag MCP. Use whenever the user asks for an accessibility audit, the WCAG part of an ADA/EN 301 549/Section 508/GIGW check, an a11y report, a caption or transcript check of site media, or wants WCAG rules stored in ai-rete-rag, even if they don't say "WCAG". Needs the ai-rete-rag MCP server connected.
---

# WCAG Audit on ai·rete·rag

Audit pages and their audio/video against WCAG 2.2 and write a report people can act on. The split of work is the point of the skill: **Claude measures, the ai-rete-rag Rete engine judges, the report only formats.** That makes every pass/fail reproducible and traceable to a cited rule, which is what an auditor or client needs when a finding is disputed.

## Architecture (C4)

### Level 1 — System context
```mermaid
C4Context
  Person(auditor, "Auditor", "Asks for a WCAG audit")
  System(skill, "wcag-audit-rete skill", "Claude running this skill")
  System_Ext(site, "Target web app/site", "Pages, forms, audio & video")
  System_Ext(browser, "Browser tools", "Built-in browser / Chrome")
  System_Ext(rete, "ai-rete-rag.com MCP", "Rete rules (domain wcag) + RAG over WCAG text")
  Rel(auditor, skill, "URL(s) + target level A/AA/AAA")
  Rel(skill, browser, "Open pages, run wcag_scan.js, inspect players")
  Rel(browser, site, "Loads")
  Rel(skill, rete, "put_rules · get_parameters · decide(full_audit)")
  Rel(skill, auditor, "WCAG report")
```

### Level 2 — Containers
```mermaid
C4Container
  Person(auditor, "Auditor")
  System_Boundary(s, "wcag-audit-rete") {
    Container(level, "Level Selector", "asks A/AA/AAA", "target_level_rank 1/2/3")
    Container(pub, "Rule Publisher", "criteria.py → build_rules.py → put_rules", "Keeps the wcag domain current")
    Container(scan, "Page Scanner", "scripts/wcag_scan.js", "DOM → counts + media inventory")
    Container(media, "Media Inspector", "Claude in the browser", "Captions, AD, transcripts, autoplay")
    Container(map, "Fact Mapper", "scripts/merge_facts.py", "Facts, sources, audit_complete")
    Container(dec, "Decider", "decide(full_audit)", "Only the engine issues verdicts")
    Container(rep, "Reporter", "scripts/build_report.py", "Report from engine firings")
  }
  System_Ext(rete, "ai-rete-rag MCP")
  Rel(pub, rete, "dry_run → put_rules, ingest_text")
  Rel(scan, map, "page facts")
  Rel(media, map, "findings.json")
  Rel(level, map, "level")
  Rel(map, dec, "facts + fact_sources")
  Rel(dec, rete, "decide")
  Rel(dec, rep, "verdict, fired codes, decision_id")
  Rel(rep, auditor, "report")
```

SOLID in practice: each container has one job (scanner and inspector never say pass/fail; reporter never re-judges). New criteria are added in `scripts/criteria.py` and become rules without touching the flow (open/closed). The mapper and reporter depend on the shared criteria table and the engine's field names, not on any particular site (dependency inversion).

## Prerequisites and data

- The ai-rete-rag MCP server (https://ai-rete-rag.com) must be connected. If its tools aren't available, say so and stop; never issue verdicts yourself instead.
- `decide` sends the audit facts (counts, page URLs and evidence notes) to ai-rete-rag.com. Tell the user this once in Step 0. If they audit a non-public site and don't want that, stop after the scan and hand over the facts instead.

## Files

- `scripts/criteria.py` — the one table of audited checks: every WCAG 2.2 success criterion (31 at A, 55 up to AA, 86 up to AAA), each with a level, fact field, method (`auto`, `review` or `manual`) and policy sentence, plus fix hints. `python scripts/criteria.py` checks that coverage is complete.
- `scripts/build_rules.py` — regenerates `rules/wcag_rules.yaml` and `references/wcag_policy.md` from that table.
- `rules/wcag_rules.yaml` — the rule set to save to the `wcag` domain (97 check rules covering all 86 criteria + 2 conformance gates).
- `references/wcag_policy.md` — plain-language policy text ingested so explanations cite it.
- `scripts/wcag_scan.js` — run inside the page; returns counts, a media inventory, offender selectors.
- `scripts/scan_local.py` — runs the scanner in headless Chromium for attached HTML files or localhost builds.
- `scripts/merge_facts.py`, `scripts/build_report.py` — fact mapping and report formatting.

## How the rules work

Every check rule tests two facts: `target_level_rank >= <its level>` (A=1, AA=2, AAA=3) and `<field> > 0`. When it fires it gives verdict `FAIL_<sc>` (e.g. `FAIL_1_2_2`) and asserts a `wcag_fail` fact. The gate rule `NON_CONFORMANT` (salience 50) fires on any `wcag_fail`; `CONFORMANT` fires only when `audit_complete == 1` and nothing failed. One domain therefore serves all three levels; the level is just a fact. A fact can feed more than one criterion: a link with no name fails both 2.4.4 and 4.1.2.

`audit_complete` is 1 only when every check for every success criterion at the target level has a value, so CONFORMANT means all of WCAG 2.2 at that level was examined, not just what a scanner can see. In practice most audits end NON_CONFORMANT or incomplete, and that is the honest outcome.

Methods: `auto` fields are measured by the scanner and final. `review` fields (`keyboard_inaccessible_controls`, `autoplay_audio_without_control`, `auto_moving_content_without_pause`, `label_not_in_accessible_name`, `inputs_missing_autocomplete`, `time_limits_without_control`) get candidate counts from the scanner but count as tested only once you put a reviewed value in `findings.json`. `manual` fields come only from `findings.json`.

## Step 0 — Ask for the level and scope

Ask in one go (AskUserQuestion where available):
- **Target level**: WCAG 2.2 A, AA or AAA. Never assume. The user chooses each audit; AA is the usual legal target, so list it first.
- **Pages**: the URL(s). If they give only a home page, propose home + up to 4 key templates (a content page, a form/login page, and every page with audio or video they know of), because WCAG conformance is per page.
- Whether any page needs a login. Don't sign in for them; they sign in in the browser themselves.
- Whether you may trigger form validation (submit forms empty or with invalid test data) for 3.3.1, 3.3.3 and 3.3.4. Only on their yes, never on payment, sign-up or other forms with real effects. Without a yes those checks stay not tested.

Also tell them in one line that the audit facts are sent to ai-rete-rag.com for the verdict.

If the user only wants the rules saved or updated, do Step 1 and stop.

## Step 1 — Make sure the rules are in ai-rete-rag

1. Call `get_parameters` with domain `wcag`. If it returns the fields in `criteria.py` (plus `target_level_rank`, `audit_complete`), the rules are in place, so skip to Step 2.
2. Otherwise (missing domain, or the user changed `criteria.py`): run `python scripts/build_rules.py`, read `rules/wcag_rules.yaml`, then call `put_rules` (domain `wcag`) with `dry_run: true`. The result is very large because it lists every rule-pair overlap. Overlaps on `target_level_rank` are expected, so only check `ok` and `errors`. Then save with `dry_run: false`.
3. Call `list_documents` for `wcag`. If `wcag22-audit-policy-v3` (or a later version) isn't there, `ingest_text` the contents of `references/wcag_policy.md` with that source name, with `supersedes` set to the version now in force, if one is listed. When publishing a later revision, use a new source name with `supersedes` set to the old one. A document can't be replaced on the day it took effect, so in that case set `effective_from` to the next day.
4. If a save is refused for the plan's domain limit, tell the user and ask which domain to delete before calling `delete_domain`. Never choose one yourself.

To **edit** rules later, call `get_rule_source` for `wcag` first and show it, then change `criteria.py` (not the YAML by hand), rebuild, dry-run and save. Hand edits to the YAML are lost on the next rebuild.

## Step 2 — Scan each page

Use the browser tools in this session (follow the browser skill for whichever browser is preferred). For each URL:
1. Navigate and wait for the page to settle. Dismiss cookie banners with the most privacy-preserving choice. Don't submit forms or click anything destructive.
2. Run the full contents of `scripts/wcag_scan.js` with the browser's JavaScript tool. It is a self-contained expression that returns a JSON string, makes no network calls and doesn't modify the page.
3. Save the result as `<page-slug>.scan.json` in the working directory.

For an HTML file the user attached, or a build served on localhost, run `python scripts/scan_local.py <file-or-localhost-url> ...` instead. It runs the same scanner in headless Chromium and writes the `.scan.json` files. It blocks outside requests, so remote images, fonts and players don't load: check those media items from the markup and say so in the evidence. The cloud workspace often can't reach public sites, so use the browser tools for live URLs. If a quick `curl` shows that it can, you may run headless Chromium there instead; then block the site's analytics scripts and every request that isn't a GET, so the audit doesn't count as visits or send a form.

The scanner measures (`auto`): title, lang, zoom lock, bypass blocks, missing alt on visible images, form labels, names of form fields, links and controls (incl. untitled iframes), empty headings, target sizes (with the 2.5.8 spacing exception), and text contrast including placeholders (it reads colours painted by elements and by their `::before` and `::after`; it skips text over images and gradients, or only partly over a coloured panel, and reports how many in `contrast_not_measured`; while that's above 0, a contrast count of 0 stays not tested until you check those visually). It also finds candidates (`review`) for click-only elements, autoplaying sound, moving media, aria-labels that don't contain the visible label, personal-data inputs without autocomplete, and meta refresh. Everything else is manual.

## Step 3 — Inspect audio and video (the media part)

For every item in each scan's `media` list, decide the facts below **by looking at the player itself**, because the DOM can't see inside YouTube/Vimeo players, and auto-generated captions or a burned-in transcript change the answer. Open the player, check its CC/subtitles menu, look for an audio-description track or a described version, and look around the player for a transcript link. Take a screenshot when it helps the evidence.

| Question | Field (count of items that fail) | Level |
|---|---|---|
| Audio-only file with no transcript? | `audio_only_without_transcript` | A |
| Video with no soundtrack and no text/audio alternative? | `video_only_without_alternative` | A |
| Prerecorded video with sound and no real captions? Auto-captions only count if the user says they've been reviewed. | `prerecorded_video_without_captions` | A |
| Prerecorded video with neither audio description nor a full descriptive transcript? | `prerecorded_video_without_ad_or_alternative` | A |
| Sound autoplays for over 3 s with no pause/stop/volume control? (Confirm the scanner's candidates.) | `autoplay_audio_without_control` | A |
| Moving/auto-playing visual over 5 s without pause? (Confirm candidates.) | `auto_moving_content_without_pause` | A |
| Live video without live captions? | `live_video_without_captions` | AA |
| Prerecorded video without audio description (a transcript is not enough at AA)? | `prerecorded_video_without_audio_description` | AA |
| No sign-language version? | `prerecorded_video_without_sign_language` | AAA |
| No full text media alternative? | `prerecorded_video_without_media_alternative` | AAA |
| Live audio with no real-time text? | `live_audio_without_alternative` | AAA |
| Background sound under speech not 20 dB quieter and not switchable? | `background_audio_too_loud` | AAA |

Some exemptions matter. Media that is itself the alternative for text, and clearly labelled as such, is exempt from 1.2.1–1.2.3 and 1.2.5. Video with no important visual information beyond what's spoken needs no audio description, so say so in the note. You can't listen to audio, so for `background_audio_too_loud` record it only if the user tells you or supplies a loudness measurement; otherwise leave it untested. A page with no media gets 0 for every media field, sourced "no media on page".

Write all reviewed values to `findings.json`:
```json
{"prerecorded_video_without_captions": {"value": 1, "source": "home: YouTube embed abc123, CC menu empty (screenshot 2)", "note": "Only auto-generated captions"},
 "autoplay_audio_without_control":    {"value": 0, "source": "home: hero video autoplays muted", "note": "Scanner candidate dismissed: muted"}}
```
A finding **replaces** the scanner's count for that field, so dismissed scanner candidates go in as `0` with the reason.

## Step 4 — Manual and review checks

Do these where the tools allow, and add results to `findings.json`. Use 0 when the page has nothing of that kind (no forms, no time limits, no gestures), with that reason as the source. Field names are in `scripts/criteria.py`.

- **Open everything first.** On every page, press each button and tab and list what opens: dialogs, forms, expanded panels, menus. Each one is part of the page, so run the scanner and the checks below in each state. A contact form behind a button is easy to miss, and it can turn a pass into a fail. Don't press anything that pays, sends, deletes or signs someone up. Some things show only to some visitors, such as a cookie banner by country: test those too, or list them as not tested.
- **Review the scanner's candidates** (`keyboard_inaccessible_controls`, `autoplay_audio_without_control`, `auto_moving_content_without_pause`, `label_not_in_accessible_name`, `inputs_missing_autocomplete`, `time_limits_without_control`): confirm or dismiss each one and record the confirmed count. A scanner 0 for keyboard access is not proof, so it is confirmed by the keyboard pass below.
- **Keyboard pass** (`keyboard_inaccessible_controls`, `keyboard_traps`, `focus_order_failures`, `focus_not_visible`, `focus_obscured`, `context_change_on_focus`, `single_key_shortcuts_without_control`; AAA: `keyboard_no_exception_failures`, `focus_partially_obscured`, `focus_indicator_too_weak`): Tab and Shift+Tab through the whole page with key presses, opening menus and dialogs with Enter/Space and closing with Escape. Screenshot as you go. Note anything you can't reach or operate, traps (including inside media players), illogical order, invisible or covered focus, and context changes on focus.
- **Zoom, reflow, spacing, orientation** (`text_resize_failures`, `reflow_failures`, `text_spacing_failures`, `orientation_locked`): resize to 640 x 400 px, the same as 200% zoom of a 1280 px window, and count anything cut off, overlapping or missing; resize to 320 px wide; inject the text-spacing CSS (`* { line-height:1.5 !important; letter-spacing:.12em !important; word-spacing:.16em !important } p { margin-bottom:2em !important }`) with the JavaScript tool and look for clipped or overlapping text; try a landscape and a portrait viewport.
- **Hover and focus content** (`hover_content_failures`): hover and focus tooltips and menus; check Escape dismisses them, the pointer can move onto them, and they stay until dismissed.
- **Structure and meaning** (`structure_not_programmatic`, `reading_order_failures`, `headings_labels_not_descriptive`, `page_title_not_descriptive`, `link_purpose_unclear`, `page_lang_incorrect`, `alt_text_not_meaningful`, `language_of_parts_missing`, `custom_control_state_not_exposed`): read the page with `read_page` (the accessibility tree) beside a screenshot. Compare visual headings, lists, tables and reading order with the tree; check alt text says what images convey; check expanded/selected/checked states on custom widgets. Read every page title and every link with the words around it: a title or link that exists but says nothing useful is a failure. Check that the declared language is the one the page is written in.
- **Visual judgement** (`color_only_indicators`, `non_text_contrast_failures`, `images_of_text`, `sensory_only_instructions`, `flashing_content_over_threshold`): judge from screenshots. For flashing, mark it only if something visibly flashes rapidly; otherwise 0 with "no flashing content seen".
- **Forms** (`inputs_without_instructions`, `errors_not_identified_in_text`, `errors_without_suggestion`, `no_error_prevention_on_commitments`, `context_change_on_input`, `redundant_entry_required`, `auth_cognitive_test_without_alternative`): read labels and instructions; change selects and checkboxes and watch for navigation. Trigger validation only if the user agreed in Step 0. `status_messages_not_announced`: check that result and error messages sit in `role="status"`, `role="alert"` or an `aria-live` region.
- **Pointer and motion** (`path_gestures_without_alternative`, `down_event_activation`, `drag_without_single_pointer_alternative`, `motion_actuation_without_alternative`): look for sliders, carousels, maps, drag-and-drop and shake/tilt features, and check for button alternatives.
- **Across pages** (`inconsistent_navigation`, `inconsistent_identification`, `inconsistent_help_location`, `missing_multiple_ways`): compare the scanned pages' navigation, icons and help links; look for search, a site map or other ways to reach pages. With only one page, these stay not tested.
- **AAA-only checks** (the remaining AAA fields): only when the target is AAA. Several need human judgement (reading level, unusual words, pronunciation); record what you can see and leave the rest not tested.

Anything you genuinely couldn't check stays out of `findings.json`. Never fill a 0 you didn't observe, because a missing field keeps `audit_complete` at 0 and stops a false CONFORMANT.

## Step 5 — Merge facts and decide

```bash
python scripts/merge_facts.py --level AA --scan *.scan.json --findings findings.json --out facts.json
```
It sums counts across pages, keeps only fields in scope for the level, ignores scanner counts for `review` fields that have no reviewed value, records each fact's source, lists `not_tested` (with the scanner's candidate counts as notes), reports coverage (success criteria fully tested out of the total at that level), and sets `audit_complete` (1 only if nothing in scope is untested). The engine's `missing_parameters` comes back empty once any failure fires, so this script, not the engine, is what decides completeness.

Call `decide` with domain `wcag`, a query such as "Does <site> conform to WCAG 2.2 Level AA?", `facts` and `fact_sources` from `facts.json`, and `response_mode: "verdict_with_explanation"`. The result is large (about 50 KB, every rule's trace) whatever the mode, and is often saved to a file. If it is, pass that file straight to the report builder. If it came back inline, keep `verdict`, the `FAIL_*` verdicts in `rule_firings`, `decision_id`, `rules_version` and `explanation`. If it carries `next_step`, relay it.

For a per-page verdict as well (useful when pages differ a lot), run `merge_facts.py` per page and `decide` once per page.

## Step 6 — Build and deliver the report

```bash
# decide() result saved to a file:
python scripts/build_report.py --facts facts.json --decision <saved-decide-result.json> \
  --site "<site name>" --scan *.scan.json --out report.md
# or from values you kept from an inline result:
python scripts/build_report.py --facts facts.json --verdict NON_CONFORMANT --fired FAIL_1_2_2,FAIL_1_4_3 \
  --decision-id <id> --rules-version <sha> --explanation explanation.md --site "<site name>" --scan *.scan.json
```
The engine's prose explanation is LLM-written and can miscount. The report labels it, and its tables (built from the engine's firings) are authoritative, so quote counts from the tables.
The report has: the engine verdict, coverage (criteria fully tested out of the total), failures with where and how to fix, an audio/video inventory, every in-scope check as Pass / Fail / Not tested / Engine mismatch, the untested list, and the audit trail (decision ID, rules version). An engine mismatch means a measured count and the engine's firings disagree; re-run `decide` and don't deliver the report until it is gone.

When the report is for an auditor or a client, add for each problem its severity (your judgement, so say so), where it is, numbered steps to see it, a marked-up picture where there's something to see, and the fix. Also state who tested, the browser and the window sizes.

Deliver it as something the user can keep and share. Use the session's document artifact type if there is one, filled from `report.md`; otherwise send `report.md` (or a .docx/.pdf if they asked for that format). In the chat reply, give the verdict, the top 3 fixes by impact (media and Level A failures first) and the count of untested criteria in a few lines.

## Honesty rules

- The verdict is the engine's. Don't soften NON_CONFORMANT or announce conformance yourself.
- Report CONFORMANT only when the engine returns it. It can't when anything is untested. Even then, say an AI-run audit is a baseline, not a certification or legal opinion, and doesn't replace testing with screen readers and disabled users.
- Always state coverage ("N of 55 criteria tested") next to the verdict, in chat and in the report.
- For ADA, EN 301 549, Section 508 or GIGW requests, say the audit covers their WCAG part only.
- Mark scanner limitations: text over images and gradients isn't contrast-checked (`contrast_not_measured`), and inline links in sentences are exempt from target size. It can't see a background that is a separate element behind the text, so look at a screenshot of an example before you report a contrast failure.
- Note in the report that each fact's source distinguishes scanner counts from your visual review.
