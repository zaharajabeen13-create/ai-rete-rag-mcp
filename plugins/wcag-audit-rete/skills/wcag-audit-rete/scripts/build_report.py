"""Reporter: format the engine's decision as a WCAG report (Markdown).

It never re-judges: a criterion is FAIL only if the engine fired its rule,
PASS only if it was measured as 0 and the engine did not fire it, NOT TESTED
when it wasn't measured, and ENGINE MISMATCH when the measured count and the
engine's firings disagree (e.g. a decide() error). The verdict line is the engine's verdict, copied as-is.

usage: python build_report.py --facts facts.json --verdict NON_CONFORMANT \
         --fired FAIL_1_2_2,FAIL_1_4_3 --decision-id <id> [--rules-version <sha>] \
         [--site "Example"] [--scan a.scan.json ...] [--explanation expl.md] [--out report.md]
"""
import argparse, json, pathlib, sys, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from criteria import in_scope, FIXES, TOTAL_SC

ap = argparse.ArgumentParser()
ap.add_argument("--facts", required=True)
ap.add_argument("--decision", help="decide() result saved to a file (plain JSON or the MCP [{type:text,text:...}] wrapper); fills verdict, fired, decision-id, rules-version, explanation")
ap.add_argument("--verdict")
ap.add_argument("--fired", default="")
ap.add_argument("--decision-id", default="")
ap.add_argument("--rules-version", default="")
ap.add_argument("--site", default="")
ap.add_argument("--scan", nargs="*", default=[])
ap.add_argument("--explanation")
ap.add_argument("--out", default="report.md")
a = ap.parse_args()

def load_decision(path):
    d = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if isinstance(d, list):  # MCP content wrapper
        d = json.loads("".join(x.get("text", "") for x in d if isinstance(x, dict)))
    return d

explanation = pathlib.Path(a.explanation).read_text(encoding="utf-8").strip() if a.explanation and pathlib.Path(a.explanation).exists() else ""
if a.decision:
    D = load_decision(a.decision)
    a.verdict = a.verdict or D.get("verdict") or "NO_VERDICT"
    a.fired = a.fired or ",".join(f["verdict"] for f in D.get("rule_firings", []) if str(f.get("verdict", "")).startswith("FAIL_"))
    a.decision_id = a.decision_id or D.get("decision_id", "")
    a.rules_version = a.rules_version or D.get("rules_version", "")
    explanation = explanation or (D.get("explanation") or "").strip()
if not a.verdict:
    sys.exit("need --verdict or --decision")

F = json.loads(pathlib.Path(a.facts).read_text(encoding="utf-8"))
facts, src, level = F["facts"], F["fact_sources"], F["level"]
fired = {x.strip() for x in a.fired.split(",") if x.strip()}
scans = [json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in a.scan]
examples = {}
for s in scans:
    for k, v in s.get("examples", {}).items():
        examples.setdefault(k, []).extend(f"{s.get('url','')} → `{e}`" for e in v)

rows, fails, passes, untested, mismatch = [], [], [], [], []
for sc, name, lvl, field, _m, _s in in_scope(level):
    code = "FAIL_" + sc.replace(".", "_")
    sibling_failed = any(c[0] == sc and c[3] != field and facts.get(c[3], 0) > 0 for c in in_scope(level))
    if field not in facts:
        status = "⚪ Not tested"; untested.append((sc, name, lvl, field))
    elif facts[field] > 0 and code in fired:
        status = "❌ Fail"; fails.append((sc, name, lvl, field))
    elif facts[field] == 0 and (code not in fired or sibling_failed):
        status = "✅ Pass"; passes.append((sc, name, lvl, field))
    else:  # measured failure the engine didn't fire, or a firing with nothing measured
        status = "⚠️ Engine mismatch"; mismatch.append((sc, name, lvl, field))
    count = facts.get(field, "—")
    rows.append(f"| {sc} | {name} | {lvl} | {status} | {count} | {src.get(field, '—')} |")

verdict_label = {"NON_CONFORMANT": "❌ Does not conform", "CONFORMANT": "✅ Conforms"}.get(a.verdict, f"⚠️ Not determined ({a.verdict})")
cov = F.get("coverage") or {}
sc_total = cov.get("sc_total", TOTAL_SC[level])
sc_tested = cov.get("sc_fully_tested", sc_total - len({u[0] for u in untested}))
L = [f"# WCAG 2.2 Level {level} audit — {a.site or ', '.join(F.get('pages', [])) or 'site'}", "",
     f"**Date:** {datetime.date.today().isoformat()}  ·  **Target:** WCAG 2.2 Level {level}  ·  **Pages:** {len(F.get('pages', []))}", "",
     "## Summary", "",
     f"**Engine verdict: {verdict_label} at Level {level}** (`{a.verdict}`)", "",
     f"**Coverage:** {sc_tested} of {sc_total} WCAG 2.2 success criteria at Level {level} fully tested.", "",
     f"{len(fails)} failing · {len(passes)} passing · {len(untested)} not tested · {len(mismatch)} engine mismatch, of {len(rows)} checks in scope.", ""]
if mismatch:
    L += [f"> ⚠️ {len(mismatch)} check(s) disagree with the engine's firings (see table). Re-run decide() before relying on this report.", ""]
if a.verdict != "NON_CONFORMANT" and untested:
    L += [f"> Conformance cannot be claimed: {len(untested)} check{'s' if len(untested) != 1 else ''} not tested, so the audit is incomplete.", ""]
if explanation:
    # Demote the engine's own headings so they nest under "Why".
    body = [ln for ln in explanation.splitlines() if not ln.startswith("#")]
    L += ["### Why (engine explanation)", "", "_Generated by the engine from the policy text; where its wording and the tables differ, the tables are authoritative._", "", "\n".join(body).strip(), ""]

if fails:
    L += ["## Failures and fixes", "", "| SC | Criterion | Level | Count | Where | How to fix |", "|---|---|---|---|---|---|"]
    for sc, name, lvl, field in fails:
        where = "<br>".join((examples.get(field) or [])[:3]) or F.get("notes", {}).get(field, src.get(field, ""))
        L.append(f"| {sc} | {name} | {lvl} | {facts[field]} | {where} | {FIXES.get(field, '')} |")
    L.append("")

media = [dict(m, page=s.get("url", "")) for s in scans for m in s.get("media", [])]
if media:
    L += ["## Audio and video inventory", "", "| Page | Type | Source | Autoplay | Captions | Descriptions | Transcript |", "|---|---|---|---|---|---|---|"]
    yn = lambda v: "yes" if v else ("no" if v is False else "?")
    for m in media:
        cap = m.get("captions_track", m.get("captions_param"))
        L.append(f"| {m['page']} | {m['kind']}{' (' + m['provider'] + ')' if m.get('provider') else ''} | {str(m.get('src',''))[:60]} | {yn(m.get('autoplay'))} | {yn(cap)} | {yn(m.get('descriptions_track'))} | {yn(m.get('transcript_nearby'))} |")
    L += ["", "Hosted players (YouTube, Vimeo, …) are cross-origin: caption availability was checked in the player itself where noted in the evidence column.", ""]

L += ["## All criteria in scope", "", "| SC | Criterion | Level | Result | Count | Evidence source |", "|---|---|---|---|---|---|"] + rows + [""]
if untested:
    L += ["## Not tested", "", "These need a manual check (keyboard, zoom, visual or listening review) before conformance can be claimed:", ""]
    L += [f"- SC {sc} {name} (Level {lvl}) — `{field}`" + (f": {F['notes'][field]}" if field in F.get("notes", {}) else "")
          for sc, name, lvl, field in untested] + [""]
L += ["## Method and audit trail", "",
      "Facts were measured by `wcag_scan.js` in a real browser and by reviewing each audio/video item; "
      "the verdict was issued by the ai·rete·rag Rete engine (domain `wcag`), not by the auditor. "
      "Automated scanning plus a manual pass by an AI agent cannot catch every WCAG issue and does not replace testing with assistive technology "
      "and disabled users, so treat this as a baseline, not a certification or legal opinion. "
      "It covers WCAG 2.2 only: EN 301 549 and Section 508 add requirements beyond WCAG (documents, software, support services) that were not audited.", "",
      f"- Decision ID: `{a.decision_id}`", f"- Rules version: `{a.rules_version}`" if a.rules_version else "- Rules version: (see decision)",
      "- Normative reference: https://www.w3.org/TR/WCAG22/", ""]
pathlib.Path(a.out).write_text("\n".join(L), encoding="utf-8")
print(a.out)
