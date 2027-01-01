"""Fact Mapper: merge scanner output + reviewed findings into decide() facts.

Measures nothing and judges nothing. It sums counts across pages, applies the
auditor's reviewed findings, and reports which in-scope criteria were not
tested, so audit_complete is set honestly (the engine's missing_parameters
can't be relied on for this).

A field counts as tested only when:
  - method "auto":   the scanner measured it on every page, or findings.json gives it.
                     Exception: contrast fields with a scanner count of 0 stay
                     untested while text over images/gradients wasn't measured.
  - method "review": findings.json gives the reviewed value. Scanner counts are
                     only candidates, recorded in notes for the auditor.
  - method "manual": findings.json gives it.

usage: python merge_facts.py --level AA --scan a.scan.json b.scan.json \
         [--findings findings.json] [--out facts.json]

findings.json: {"<rule field>": {"value": <int>, "source": "<where seen>", "note": "<optional>"}}
A finding replaces the scanner's count for that field (it is the reviewed value).
"""
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from criteria import RANK, METHOD, TOTAL_SC, in_scope

ap = argparse.ArgumentParser()
ap.add_argument("--level", required=True, choices=["A", "AA", "AAA", "a", "aa", "aaa"])
ap.add_argument("--scan", nargs="*", default=[])
ap.add_argument("--findings")
ap.add_argument("--out", default="facts.json")
a = ap.parse_args()
level = a.level.upper()
scope = {c[3] for c in in_scope(level)}
CONTRAST = {"text_contrast_failures", "enhanced_contrast_failures"}

read = lambda p: json.loads(pathlib.Path(p).read_text(encoding="utf-8"))

scanned, seen_on = {}, {}
pages, unmeasured = [], 0
for p in a.scan:
    s = read(p)
    pages.append(s.get("url", p))
    unmeasured += int(s.get("contrast_not_measured", 0) or 0)
    for k, v in s.get("facts", {}).items():
        if k in scope:
            scanned[k] = scanned.get(k, 0) + int(v)
            seen_on[k] = seen_on.get(k, 0) + 1

facts, sources, notes = {}, {}, {}
for k, v in scanned.items():
    m = METHOD.get(k)
    if m == "auto" and seen_on[k] == len(a.scan):
        if k in CONTRAST and v == 0 and unmeasured:
            notes[k] = f"Scanner found 0, but {unmeasured} text element(s) were not measured, because the background is an image, a gradient or a panel under part of the text; review them visually."
            continue
        facts[k], sources[k] = v, "wcag_scan.js"
    elif m == "review":
        notes[k] = f"Scanner found {v} candidate(s); needs reviewed value in findings.json."

if a.findings:
    for k, f in read(a.findings).items():
        if k not in scope:
            continue
        facts[k] = int(f["value"])
        sources[k] = f.get("source", "auditor review")
        if f.get("note"):
            notes[k] = f["note"]
        elif k in notes:
            del notes[k]

not_tested = sorted(scope - facts.keys())
# A success criterion is fully tested only when every one of its fields is.
untested_sc = {c[0] for c in in_scope(level) if c[3] not in facts}
facts["target_level_rank"] = RANK[level]
facts["audit_complete"] = 0 if not_tested else 1
sources["target_level_rank"] = "user"
sources["audit_complete"] = "merge_facts.py"

out = {"level": level, "pages": pages, "facts": facts, "fact_sources": sources,
       "not_tested": not_tested, "notes": notes,
       "coverage": {"sc_total": TOTAL_SC[level], "sc_fully_tested": TOTAL_SC[level] - len(untested_sc)}}
pathlib.Path(a.out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"facts": facts, "fact_sources": sources, "not_tested": not_tested, "coverage": out["coverage"]}, ensure_ascii=False))
