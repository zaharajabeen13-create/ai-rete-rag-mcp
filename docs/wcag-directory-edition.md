# wcag-audit-rete: Claude directory edition

The edition in `directory/wcag-audit-rete` holds only instructions and data, with no helper scripts.
The edition in `plugins/wcag-audit-rete` has the scripts and is for the marketplace in this repo.

## C4 container diagram

```mermaid
C4Container
  title wcag-audit-rete, Claude directory edition
  Person(user, "Auditor", "Picks pages and WCAG level")
  System_Boundary(p, "directory/wcag-audit-rete") {
    Container(skill, "Skill", "SKILL.md", "Audit steps, fact merge, report format")
    Container(scanner, "Page scanner", "references/scanner.md", "Counts and media inventory; never judges")
    Container(criteria, "Criteria and policy", "references/*.md", "86 success criteria, fields, fixes")
    Container(rules, "Rule set", "rules/wcag_rules.yaml", "91 check rules, 2 gates")
  }
  System_Ext(browser, "Browser tool", "Opens the audited pages")
  System_Ext(rete, "ai-rete-rag MCP", "Rete engine issues every verdict")
  Rel(user, skill, "Asks for an audit")
  Rel(skill, scanner, "Reads scanner code")
  Rel(skill, criteria, "Reads scope and fixes")
  Rel(skill, rules, "Reads rules to save")
  Rel(skill, browser, "Runs scanner, reviews pages")
  Rel(skill, rete, "Saves rules, sends facts, gets verdict")
```
