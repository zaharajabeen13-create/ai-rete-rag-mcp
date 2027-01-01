# wcag-audit-rete: how the scanner reads text contrast

**Problem.** Up to 0.3.0 the page scanner looked for a text's background only in
the elements around it. A colour painted by `::before` or `::after` was
invisible to it. On the home page of the GOV.UK Design System, with the phone
menu open, it reported 122 contrast failures for blue links on a white panel
(6.08:1 on screen). The same gap also hid real failures, such as text under a
pale overlay.

**Fix (0.3.1).** The scanner reads those panels too, and puts every layer in the
order the browser paints it. What it can't read for certain is counted in
`contrast_not_measured`, not guessed.

## C4 component view

```mermaid
C4Component
  title Page scanner, text contrast check
  System_Ext(page, "Audited page", "Elements and their styles")
  Container_Ext(merge, "Fact merge", "merge_facts.py or Step 5", "Turns counts into facts")
  Container_Boundary(scan, "Page scanner") {
    Component(finder, "Text finder", "TreeWalker", "Every visible text and its box")
    Component(maths, "Contrast maths", "measureText", "Fail, pass or not measured")
    Component(panels, "Panel finder", "panelOf, originOf", "Colour and place of before and after panels")
    Component(reader, "Background reader", "paintOf", "Layers under and over one text")
    Component(order, "Layer order", "stacks, zOf", "Which layer is painted on top")
  }
  Rel(finder, page, "Reads")
  Rel(maths, merge, "Counts")
  Rel(finder, maths, "Text")
  Rel(maths, reader, "Asks for layers")
  Rel(reader, panels, "Panels")
  Rel(reader, order, "Asks for order")
  UpdateRelStyle(finder, page, $offsetX="8", $offsetY="-30")
  UpdateRelStyle(maths, merge, $offsetX="8", $offsetY="-30")
  UpdateRelStyle(finder, maths, $offsetX="-14", $offsetY="-14")
  UpdateRelStyle(maths, reader, $offsetX="8", $offsetY="0")
  UpdateRelStyle(reader, panels, $offsetX="-20", $offsetY="-14")
  UpdateRelStyle(reader, order, $offsetX="12", $offsetY="14")
  UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
```

SOLID: each part has one job. A new kind of background goes into the panel
finder, and the contrast maths stays as it is. The code is the same, word for
word, in `plugins/` (a script) and `directory/` (text in `scanner.md`).

## What the scanner does with each background

| What is there | Result |
| --- | --- |
| A colour under all of the text, solid or see-through | Measured |
| A see-through colour over all of the text | Measured, with the colour over both text and background |
| A picture, a gradient, or a colour in a newer format such as `oklch()` | Not measured |
| A panel under part of the text, one that is turned or clipped, or a blur that reaches the text | Not measured |
| A line, a side bar or a panel beside the text | Ignored |
| A panel that is hidden, fully see-through or squashed flat | Ignored |
| A picture texture fainter than 5% | Ignored, though it can tip a borderline ratio |

## Known limits

- A background that is a separate element behind the text, such as a photo
  behind a headline, isn't seen. That text can be reported as a failure.
- Text meant only for screen readers is measured although nobody sees it.

So the skill tells the auditor to look at a screenshot before reporting a
contrast failure.

## Tests

`tests/test_wcag_scanner.py` runs both editions on
`tests/fixtures/wcag_backgrounds.html` and compares each answer with what a
person sees. It needs Playwright and Chromium, and is skipped without them.
