# OmniGraffle skill — usage examples

Worked examples for the [`omnigraffle`](../../skills/omnigraffle/SKILL.md) skill, using its real
CLI (`skills/omnigraffle/scripts/grafflectl`). All commands below require **macOS with the
OmniGraffle app installed** except where noted otherwise.

Sample inputs used below: [`figure-1.svg`](figure-1.svg) (a single labeled box) and
[`figure-2.svg`](figure-2.svg) (two boxes joined by an arrow) — both small, hand-written, original
SVGs for illustration only.

## 1. Convert one SVG to one OmniGraffle document

```bash
skills/omnigraffle/scripts/grafflectl import-svg examples/omnigraffle/figure-1.svg figure-1.graffle
```

This calls OmniGraffle's own native SVG importer (not a custom translator) and saves the result as
a `.graffle` document.

**Equivalent Claude request:**

> "Convert figure-1.svg to an OmniGraffle document."

## 2. Combine multiple SVGs into one document, one canvas each

```bash
skills/omnigraffle/scripts/grafflectl combine combined.graffle \
  examples/omnigraffle/figure-1.svg \
  examples/omnigraffle/figure-2.svg
```

`combine` imports each SVG into its **own canvas** inside a single `.graffle` document, and names
each canvas after its source file — so `combined.graffle` ends up with two canvases,
`figure-1` and `figure-2`, rather than merging both SVGs onto one canvas.

**Equivalent Claude request:**

> "Combine figure-1.svg and figure-2.svg into one .graffle file, one canvas each."

## 3. Validate the result

```bash
# Structural checks (archive integrity, plist parses, referenced assets exist) —
# does not require OmniGraffle to be running:
skills/omnigraffle/scripts/grafflectl validate combined.graffle

# Visual check — exports every canvas as a PNG so you can eyeball the result:
skills/omnigraffle/scripts/grafflectl render combined.graffle out/
```

**Equivalent Claude request:**

> "Validate combined.graffle and render it so I can check it visually."

### What "validated" actually means here

`grafflectl validate` performs **structural** validation only (archive/plist/asset checks) and
works without OmniGraffle installed. Full validation — confirming OmniGraffle can actually open,
save, close, and reopen the document, and that every canvas renders — requires OmniGraffle itself
and is described in the skill's [`references/validation.md`](../../skills/omnigraffle/references/validation.md).
The skill is explicit about which kind of validation ran; it never reports a document as
"validated" when only structural checks were performed.

### Editability is checked per run, not assumed

Whether the shapes in `figure-1.graffle` / `combined.graffle` remain individually editable (as
separate paths/groups/text) or land as one flattened image group depends on the source SVG's
content and the installed OmniGraffle version. The skill checks this by comparing the imported
document's graphic count/classes against the source SVG's element count and reports which
happened — it does not guarantee editability in either direction.
