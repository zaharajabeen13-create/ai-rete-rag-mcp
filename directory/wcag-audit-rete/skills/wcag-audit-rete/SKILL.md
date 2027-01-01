---
name: wcag-audit-rete
description: Audit a web app or site against all WCAG 2.2 success criteria (Level A, AA or AAA, asked each time) including its audio and video — captions, transcripts, audio description, autoplaying sound — and produce a WCAG conformance report whose verdicts come from the ai·rete·rag rule engine (domain `wcag`). Also saves or updates the WCAG rules in the ai-rete-rag MCP. Use whenever the user asks for an accessibility audit, the WCAG part of an ADA/EN 301 549/Section 508/GIGW check, an a11y report, a caption or transcript check of site media, or wants WCAG rules stored in ai-rete-rag, even if they don't say "WCAG". Needs the ai-rete-rag MCP server connected.
---

# WCAG Audit on ai·rete·rag

Audit pages and their audio/video against WCAG 2.2 and write a report people can act on. The split of work is the point of the skill: **Claude measures, the ai-rete-rag Rete engine judges, the report only formats.** That makes every pass/fail reproducible and traceable to a cited rule, which is what an auditor or client needs when a finding is disputed.

## How the work is split

```mermaid
flowchart LR
  U[Auditor: pages + level] --> S[Scan each page<br>references/scanner.md]
  S --> M[Inspect media<br>and manual checks]
  M --> F[Merge facts<br>Step 5]
  F --> D[decide, domain wcag<br>ai-rete-rag engine]
  D --> R[Report from the<br>engine's firings]
```

The scanner and your review never say pass or fail. The report never re-judges. Only the engine issues verdicts.

## Prerequisites and data

- The ai-rete-rag MCP server that comes with this plugin must be connected. If its tools aren't available, say so and stop; never issue verdicts yourself instead.
- `decide` sends the audit facts (counts, page addresses and evidence notes) to the ai·rete·rag service. Tell the user this once in Step 0. If they audit a non-public site and don't want that, stop after the scan and hand over the facts instead.
- A browser tool that can navigate and run JavaScript in the page (the built-in browser or Claude in Chrome).

## Files

- `references/criteria.md` — the table of audited checks: every WCAG 2.2 success criterion (31 at A, 55 up to AA, 86 up to AAA), each with a level, fact field, method (`auto`, `review` or `manual`) and a fix hint.
- `rules/wcag_rules.yaml` — the rule set to save to the `wcag` domain (97 check rules covering all 86 criteria + 2 conformance gates).
- `references/wcag_policy.md` — plain-language policy text ingested so explanations cite it.
- `references/scanner.md` — the page scanner, run in the browser; returns counts, a media inventory and offender selectors.

## How the rules work

Every check rule tests two facts: `target_level_rank >= <its level>` (A=1, AA=2, AAA=3) and `<field> > 0`. When it fires it gives verdict `FAIL_<sc>` (e.g. `FAIL_1_2_2`) and asserts a `wcag_fail` fact. The gate rule `NON_CONFORMANT` (salience 50) fires on any `wcag_fail`; `CONFORMANT` fires only when `audit_complete == 1` and nothing failed. One domain therefore serves all three levels; the level is just a fact. A fact can feed more than one criterion: a link with no name fails both 2.4.4 and 4.1.2.

`audit_complete` is 1 only when every field in scope at the target level has a value, so CONFORMANT means all of WCAG 2.2 at that level was examined, not just what a scanner can see. In practice most audits end NON_CONFORMANT or incomplete, and that is the honest outcome.

Methods: `auto` fields are measured by the scanner and final. `review` fields (`keyboard_inaccessible_controls`, `autoplay_audio_without_control`, `auto_moving_content_without_pause`, `label_not_in_accessible_name`, `inputs_missing_autocomplete`, `time_limits_without_control`) get candidate counts from the scanner but count as tested only once you record a reviewed value in `findings.json`. `manual` fields come only from `findings.json`.

## Step 0 — Ask for the level and scope

Ask in one go (AskUserQuestion where available):
- **Target level**: WCAG 2.2 A, AA or AAA. Never assume. The user chooses each audit; AA is the usual legal target, so list it first.
- **Pages**: the page address or addresses. If they give only a home page, propose home + up to 4 key templates (a content page, a form/login page, and every page with audio or video they know of), because WCAG conformance is per page.
- Whether any page needs a login. Don't sign in for them; they sign in in the browser themselves.
- Whether you may trigger form validation (submit forms empty or with invalid test data) for 3.3.1, 3.3.3 and 3.3.4. Only on their yes, never on payment, sign-up or other forms with real effects. Without a yes those checks stay not tested.

Also tell them in one line that the audit facts are sent to the ai·rete·rag service for the verdict.

If the user only wants the rules saved or updated, do Step 1 and stop.

## Step 1 — Make sure the rules are in ai-rete-rag

1. Call `get_parameters` with domain `wcag`. If it returns every field in `references/criteria.md` (plus `target_level_rank`, `audit_complete`), the rules are in place, so skip to Step 2.
2. Otherwise, read `rules/wcag_rules.yaml` and call `put_rules` (domain `wcag`) with its contents and `dry_run: true`. The result is very large because it lists every rule-pair overlap. Overlaps on `target_level_rank` are expected, so only check `ok` and `errors`. Then save with `dry_run: false`.
3. Call `list_documents` for `wcag`. If `wcag22-audit-policy-v3` (or a later version) isn't there, `ingest_text` the contents of `references/wcag_policy.md` with that source name, with `supersedes` set to the version now in force, if one is listed. A document can't be replaced on the day it took effect, so in that case set `effective_from` to the next day.
4. If a save is refused for the plan's domain limit, tell the user and ask which domain to delete before calling `delete_domain`. Never choose one yourself.

To **edit** rules later, call `get_rule_source` for `wcag` first and show it, make the change the user asks for, then dry-run and save with `put_rules`. Keep each rule's `citation`. A rule added for a new field also needs that field in your merged facts, or it can never fire.

## Step 2 — Scan each page

Use the browser tools in this session. For each page:
1. Navigate and wait for the page to settle. Dismiss cookie banners with the most privacy-preserving choice. Don't submit forms or click anything destructive.
2. Run the scanner: pass the code in the fenced block of `references/scanner.md`, unchanged, to the browser's JavaScript tool.
3. Save the returned JSON as `<page-slug>.scan.json` in the working directory, so the facts and evidence can be checked later.

For an HTML file the user attached, or a build served on localhost, open it in the browser the same way (if the browser can't open it, say so and ask for a page address it can reach) and run the same scanner.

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

Do these where the tools allow, and add results to `findings.json`. Use 0 when the page has nothing of that kind (no forms, no time limits, no gestures), with that reason as the source. Field names are in `references/criteria.md`.

- **Open everything first.** On every page, press each button and tab and list what opens: dialogs, forms, expanded panels, menus. Each one is part of the page, so run the scanner and the checks below in each state. A contact form behind a button is easy to miss, and it can turn a pass into a fail. Don't press anything that pays, sends, deletes or signs someone up. Some things show only to some visitors, such as a cookie banner by country: test those too, or list them as not tested.
- **Review the scanner's candidates** (`keyboard_inaccessible_controls`, `autoplay_audio_without_control`, `auto_moving_content_without_pause`, `label_not_in_accessible_name`, `inputs_missing_autocomplete`, `time_limits_without_control`): confirm or dismiss each one and record the confirmed count. A scanner 0 for keyboard access is not proof, so it is confirmed by the keyboard pass below.
- **Keyboard pass** (`keyboard_inaccessible_controls`, `keyboard_traps`, `focus_order_failures`, `focus_not_visible`, `focus_obscured`, `context_change_on_focus`, `single_key_shortcuts_without_control`; AAA: `keyboard_no_exception_failures`, `focus_partially_obscured`, `focus_indicator_too_weak`): Tab and Shift+Tab through the whole page with key presses, opening menus and dialogs with Enter/Space and closing with Escape. Screenshot as you go. Note anything you can't reach or operate, traps (including inside media players), illogical order, invisible or covered focus, and context changes on focus.
- **Zoom, reflow, spacing, orientation** (`text_resize_failures`, `reflow_failures`, `text_spacing_failures`, `orientation_locked`): resize to 640 x 400 px, the same as 200% zoom of a 1280 px window, and count anything cut off, overlapping or missing; resize to 320 px wide; add the WCAG text-spacing style below with the JavaScript tool (append it in a `style` element) and look for clipped or overlapping text; try a landscape and a portrait viewport.
  ```css
  * { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important }
  p { margin-bottom: 2em !important }
  ```
- **Hover and focus content** (`hover_content_failures`): hover and focus tooltips and menus; check Escape dismisses them, the pointer can move onto them, and they stay until dismissed.
- **Structure and meaning** (`structure_not_programmatic`, `reading_order_failures`, `headings_labels_not_descriptive`, `page_title_not_descriptive`, `link_purpose_unclear`, `page_lang_incorrect`, `alt_text_not_meaningful`, `language_of_parts_missing`, `custom_control_state_not_exposed`): read the page's accessibility tree beside a screenshot. Compare visual headings, lists, tables and reading order with the tree; check alt text says what images convey; check expanded/selected/checked states on custom widgets. Read every page title and every link with the words around it: a title or link that exists but says nothing useful is a failure. Check that the declared language is the one the page is written in.
- **Visual judgement** (`color_only_indicators`, `non_text_contrast_failures`, `images_of_text`, `sensory_only_instructions`, `flashing_content_over_threshold`): judge from screenshots. For flashing, mark it only if something visibly flashes rapidly; otherwise 0 with "no flashing content seen".
- **Forms** (`inputs_without_instructions`, `errors_not_identified_in_text`, `errors_without_suggestion`, `no_error_prevention_on_commitments`, `context_change_on_input`, `redundant_entry_required`, `auth_cognitive_test_without_alternative`): read labels and instructions; change selects and checkboxes and watch for navigation. Trigger validation only if the user agreed in Step 0. `status_messages_not_announced`: check that result and error messages sit in `role="status"`, `role="alert"` or an `aria-live` region.
- **Pointer and motion** (`path_gestures_without_alternative`, `down_event_activation`, `drag_without_single_pointer_alternative`, `motion_actuation_without_alternative`): look for sliders, carousels, maps, drag-and-drop and shake/tilt features, and check for button alternatives.
- **Across pages** (`inconsistent_navigation`, `inconsistent_identification`, `inconsistent_help_location`, `missing_multiple_ways`): compare the scanned pages' navigation, icons and help links; look for search, a site map or other ways to reach pages. With only one page, these stay not tested.
- **AAA-only checks** (the remaining AAA fields): only when the target is AAA. Several need human judgement (reading level, unusual words, pronunciation); record what you can see and leave the rest not tested.

Anything you genuinely couldn't check stays out of `findings.json`. Never fill a 0 you didn't observe, because a missing field keeps `audit_complete` at 0 and stops a false CONFORMANT.

## Step 5 — Merge facts and decide

Build `facts.json` from the scans and findings, mechanically, following these rules exactly. Don't judge anything here.

1. **Scope**: the in-scope rows are those in `references/criteria.md` whose level is at or below the target level. Ignore every other field.
2. **Scanner counts** (from each scan's `facts`): for each in-scope field, sum the count over all pages.
   - An `auto` field is a fact only if **every** scanned page reported it. Its source is `scanner`.
   - Exception: if `text_contrast_failures` or `enhanced_contrast_failures` sums to 0 while any page has `contrast_not_measured` above 0, it is **not** a fact; add a note saying how many elements were not measured.
   - A `review` field's scanner count is never a fact; add a note "Scanner found N candidate(s); needs a reviewed value."
3. **Findings**: every in-scope entry in `findings.json` becomes a fact with its `value`, its `source`, and its `note` (which replaces any scanner note).
4. **Not tested**: every in-scope field that has no fact. A success criterion is fully tested only when all of its rows are facts.
5. Add `target_level_rank` (A=1, AA=2, AAA=3, source `user`) and `audit_complete` (1 if nothing in scope is untested, else 0, source `merge`).
6. **Check your work before deciding**: count the in-scope fields (a field with two rows counts once), the facts and the not-tested fields, and confirm facts + not tested = in scope. Coverage is fully tested success criteria out of 31 (A), 55 (AA) or 86 (AAA).

Save it as:
```json
{"level": "AA", "pages": ["<page address>"],
 "facts": {"page_missing_title": 0, "target_level_rank": 2, "audit_complete": 0},
 "fact_sources": {"page_missing_title": "scanner", "target_level_rank": "user", "audit_complete": "merge"},
 "not_tested": ["keyboard_traps"], "notes": {"keyboard_traps": "..."},
 "coverage": {"sc_total": 55, "sc_fully_tested": 12}}
```

Call `decide` with domain `wcag`, a query such as "Does <site> conform to WCAG 2.2 Level AA?", `facts` and `fact_sources` from `facts.json`, and `response_mode: "verdict_with_explanation"`. The result is large (every rule's trace). Keep `verdict`, the `FAIL_*` verdicts in `rule_firings`, `missing_parameters`, `decision_id`, `rules_version` and `explanation`. If it carries `next_step`, relay it.

**Second guard:** if the engine returns `CONFORMANT` but `missing_parameters` lists any in-scope field, your merge missed something. Set `audit_complete` to 0, add those fields to not tested, and decide again. Never report CONFORMANT in that case.

For a per-page verdict as well (useful when pages differ a lot), merge and decide once per page.

## Step 6 — Build and deliver the report

The report formats the engine's decision; it never re-judges. For every in-scope row, set its status by these rules:

| Status | When |
|---|---|
| ❌ Fail | the field's count is above 0 **and** the engine fired `FAIL_<sc>` (dots in the SC number become underscores) |
| ✅ Pass | the count is 0 **and** either the engine didn't fire `FAIL_<sc>`, or another row of the same SC has a count above 0 |
| ⚪ Not tested | the field is not a fact |
| ⚠️ Engine mismatch | anything else: a measured failure the engine didn't fire, or a firing with nothing measured |

The verdict label is "❌ Does not conform" for `NON_CONFORMANT`, "✅ Conforms" for `CONFORMANT`, and "⚠️ Not determined (<verdict>)" for anything else, including no verdict.

Write `report.md` with these sections, in order:
1. `# WCAG 2.2 Level <level> audit — <site>`, then date, target and page count.
2. **Summary**: the engine verdict and its code; "**Coverage:** N of 55 WCAG 2.2 success criteria at Level AA fully tested"; counts of failing, passing, not tested and engine-mismatch checks. If any mismatch: a warning to re-run `decide` before relying on the report. If the verdict isn't NON_CONFORMANT and anything is untested: "Conformance cannot be claimed: N checks not tested, so the audit is incomplete."
3. **Why (engine explanation)**: the engine's explanation with its own headings removed, under the line "Generated by the engine from the policy text; where its wording and the tables differ, the tables are authoritative." It is LLM-written and can miscount, so quote counts from the tables.
4. **Failures and fixes**: SC, criterion, level, count, where (up to 3 `page → selector` examples from the scans, else the note or source), and the fix hint from `references/criteria.md`.
5. **Audio and video inventory**: page, type (and provider), source, autoplay, captions, descriptions, transcript, as yes/no/?; then the line that hosted players are cross-origin, so captions were checked in the player itself where the evidence says so.
6. **All criteria in scope**: SC, criterion, level, result, count, evidence source.
7. **Not tested**: each untested row with its field and note, introduced by "These need a manual check (keyboard, zoom, visual or listening review) before conformance can be claimed".
8. **Method and audit trail**: facts were measured by the page scanner in a real browser and by reviewing each audio/video item; the verdict was issued by the ai·rete·rag Rete engine (domain `wcag`), not by the auditor; automated scanning plus an AI agent's manual pass can't catch every WCAG issue and doesn't replace testing with assistive technology and disabled users, so this is a baseline, not a certification or legal opinion; it covers WCAG 2.2 only, not the extra requirements of EN 301 549 or Section 508. Then the decision ID, the rules version and a link to the W3C's WCAG 2.2 Recommendation.

Before delivering, recount the statuses in the table against the summary line. Don't deliver a report with an engine mismatch: re-run `decide` until it's gone.

Deliver it as something the user can keep and share. Use the session's document artifact type if there is one, filled from `report.md`; otherwise send `report.md` (or a .docx/.pdf if they asked for that format). In the chat reply, give the verdict, the top 3 fixes by impact (media and Level A failures first) and the count of untested criteria in a few lines.

When the report is for an auditor or a client, add for each problem its severity (your judgement, so say so), where it is, numbered steps to see it, a marked-up picture where there's something to see, and the fix. Also state who tested, the browser and the window sizes.

## Honesty rules

- The verdict is the engine's. Don't soften NON_CONFORMANT or announce conformance yourself.
- Report CONFORMANT only when the engine returns it and `missing_parameters` is empty. Even then, say an AI-run audit is a baseline, not a certification or legal opinion, and doesn't replace testing with screen readers and disabled users.
- Always state coverage ("N of 55 criteria tested") next to the verdict, in chat and in the report.
- For ADA, EN 301 549, Section 508 or GIGW requests, say the audit covers their WCAG part only.
- Mark scanner limitations: text over images and gradients isn't contrast-checked (`contrast_not_measured`), and inline links in sentences are exempt from target size. It can't see a background that is a separate element behind the text, so look at a screenshot of an example before you report a contrast failure.
- Note in the report that each fact's source distinguishes scanner counts from your visual review.
