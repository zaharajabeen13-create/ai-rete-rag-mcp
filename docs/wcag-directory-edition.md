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
    Container(rules, "Rule set", "rules/wcag_rules.yaml", "97 check rules, 2 gates")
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

## Release branch: `claude-directory`

The developer portal should track the `claude-directory` branch, not `main`.
That branch holds only `directory/wcag-audit-rete` and `LICENSE`, so the root
README and its install steps are not next to the submitted plugin.

```mermaid
C4Container
  title Directory branch for wcag-audit-rete
  Person(dev, "Maintainer", "Releases the plugin")
  System_Boundary(repo, "ai-rete-rag-mcp repo") {
    Container(main, "main", "Git branch", "MCP server, marketplace edition, root README with install steps")
    Container(dir, "claude-directory", "Git branch", "Only directory/wcag-audit-rete and LICENSE")
  }
  System_Ext(portal, "Claude developer portal", "Scans the tracked branch")
  Rel(dev, main, "Develops on")
  Rel(main, dir, "Plugin folder copied at release")
  Rel(portal, dir, "Tracks and scans")
```

- Edit the plugin on `main`, raise `version`, then copy the folder to the release branch.
- Keep the folder path the same: the portal can't change it after submission.
- Never merge `claude-directory` into `main`. It has its own history.

To release, run the checks in the next section, then, with both branches fetched:

```bash
git switch claude-directory
git rm -rq directory/wcag-audit-rete
git checkout main -- directory/wcag-audit-rete
git commit -m "wcag-audit-rete <version>"
git push origin claude-directory
```

## Text the directory refuses

The portal checks the words in every file of the plugin. It refuses commands,
setup steps, package names, variables, settings file names and web addresses.
Links may stay in the plugin's README and in the link fields of `plugin.json`,
as long as no other text names those files or fields. The report names a file
and a category, not the words.

Code in `scanner.md` counts as text, and a property name can read like a web
address. 0.2.6 replaced `el.id`, `el.name` and `r.top` for that reason. Avoid
properties that end like one, such as `.bg`, and use `getAttribute('id')` or `r.y`.

Don't write "Claude plugin" in the plugin's README. It reads like the
`claude plugin` command, and it is the likely reason 0.2.4 to 0.2.7 were refused
under "README.md (install)" although the file never says "install". The
directory doesn't publish its word list, so this comes from comparing READMEs:
all 6 that were refused that way (four of ours, two from other public plugins)
had the phrase, and none of the 15 others compared did.

Before a release, the first command must pass and the other two must print
nothing:

```bash
claude plugin validate --strict --profile directory directory/wcag-audit-rete
grep -rniE 'claude[ -]plugin|install|download' directory/wcag-audit-rete/README.md directory/wcag-audit-rete/skills
grep -rnE 'https?://' directory/wcag-audit-rete/skills
```
