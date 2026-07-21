# Conversion workflows

## SVG → OmniGraffle

Triggered by requests like "convert `/path/design.svg` to `/path/design.graffle`."

### 1. Validate and inventory the source SVG

Before touching OmniGraffle, confirm the SVG parses (`xmllint --noout <file>` or Python's
`xml.etree.ElementTree`) and build a short inventory of what it contains, since this is what gets
compared against the result later:

- `viewBox`, `width`, `height`
- path count, group count, text element count
- fonts referenced (`font-family` values)
- transforms present (translate/rotate/scale/matrix) and on which elements
- gradients (linear/radial) and where they're applied
- clipping paths (`clip-path`) and masks (`mask`)
- markers (arrowheads defined via `<marker>`)
- embedded images (`<image>` with a `data:` URI) vs external image references (`href`/`xlink:href`
  pointing outside the file)

A short Python script using `xml.etree.ElementTree` or `lxml` is enough — don't write a full SVG
parser; the goal is a checklist to compare against, not a renderer.

### 2. Resolve missing or external resources

If the SVG references external files (fonts, images) that aren't reachable, resolve them if the
source and its assets were provided together (e.g. relative image paths alongside the SVG); if a
reference truly can't be resolved, note it and continue rather than blocking — OmniGraffle will
either substitute or flag it, and that becomes part of the diff check in step 5.

### 3. Import through OmniGraffle natively

```bash
scripts/omnigraffle_bridge.applescript import-svg "<source>.svg" "<output>.graffle"
```

This opens/imports the SVG using OmniGraffle's own importer and saves the result as a native
document. Do not write a custom SVG-to-plist translator — OmniGraffle's importer is the only path
guaranteed to produce a document OmniGraffle itself considers well-formed.

### 4. Check whether the import stayed editable

Native SVG import can land two ways depending on the SVG's content and the installed version:
individual editable shapes (paths, groups, text as distinct graphics) or one flattened
image/placed-object graphic. Use `scripts/grafflectl inventory` on the resulting `.graffle` and
compare the graphic count/classes against the source SVG's element count. If everything came in as a
single opaque graphic rather than the expected shape/group/text breakdown, **report this truthfully**
— it's a real limitation of the specific SVG or the installed OmniGraffle version, not something to
paper over.

Preserve canvas dimensions and aspect ratio — the resulting canvas size should match the source
`viewBox`/`width`/`height` (accounting for any unit conversion OmniGraffle applies). Don't rasterize
unless the user explicitly asked for a flattened result, or the source genuinely contains features
OmniGraffle can't import as vectors (in which case, say which features and why).

### 5. Visual diff against the source

Render both the source SVG and the resulting `.graffle` at matching dimensions:

```bash
scripts/grafflectl render "<output>.graffle" /tmp/<workdir>/rendered/
# and, separately, rasterize the source SVG at the same pixel dimensions for comparison
# (e.g. via `rsvg-convert`/`qlmanage -t` if available, or OmniGraffle's own export of an
# intermediate import used purely for the visual check)
```

Compare the two renders (visually, or with a pixel-diff tool if one is available) and check
specifically for: missing graphics, displaced objects, changed colors, broken gradients, incorrect
transparency, incorrect clipping, font substitution, altered text, incorrect line endings/arrowheads,
and unexpected flattening. Cross-reference against the inventory from step 1 — every path/group/text
element counted there should be traceable to something in the result.

### 6. Correct and re-validate

Fix any confirmed difference (re-import with adjusted resource resolution, or a narrow native edit via
the bridge for a specific graphic), then repeat the full validation pass in `references/validation.md`
— save, close, reopen, render — before calling the conversion done. A single validation pass that
happens to look right is not suf ficient; the reopen-and-render step must succeed after the final
save.

## Multiple SVGs → one document, one canvas each

Triggered by requests like "combine these figures into one OmniGraffle document, one canvas per
diagram." Each SVG is opened as its own single-canvas document, that canvas is renamed after its
source file, then copied (`duplicate canvas 1 of srcDoc to end of canvases of targetDoc` — the
Standard Suite `duplicate` command's location-specifier form) into a running target document, and
the source document is closed without saving. The first SVG's own document becomes the target so
there's no throwaway "blank new document" step.

```bash
scripts/grafflectl combine "<output>.graffle" "<svg1>" "<svg2>" ... "<svgN>"
```

Canvas order matches the order the SVG paths were given, and each canvas is named after its source
file's base name (extension stripped). As with single-file SVG import, this relies on the async
settle delay discussed in `references/automation.md` — a document opened just before its canvas gets
duplicated needs the same brief wait for its shapes to land before the duplicate happens, or the
copied canvas will be empty. After combining, run `grafflectl inventory` on the result and confirm
canvas count equals the number of source files and canvas names match — then follow the full
validation pass (`references/validation.md`) before calling it done.

## OmniGraffle → PDF / PNG / SVG (export)

```bash
scripts/omnigraffle_bridge.applescript export-pdf "<input>.graffle" "<output>.pdf"
scripts/omnigraffle_bridge.applescript export-png "<input>.graffle" "<output>.png"
scripts/omnigraffle_bridge.applescript export-svg "<input>.graffle" "<output>.svg"
```

Confirm afterward: the output file exists and is non-empty, the page/canvas count in a multi-canvas
export matches the source document's canvas count, and (for PNG) the pixel dimensions correspond to
the canvas size at the requested scale. For a document with multiple canvases, check whether the
export produced one file per canvas or a single multi-page file, and say which, so the person on the
other end isn't surprised.

## Visio → OmniGraffle

OmniGraffle can open `.vsdx`/legacy `.vsd` directly in recent versions. Use the same pattern as SVG
import: confirm the installed version's dictionary/Automation surface actually supports opening the
Visio file (check `references/automation.md` step 2 first — don't assume), open/import it, save as
native `.graffle`, then run the same inventory-and-diff pass, adapted to what a Visio document
exposes (pages instead of an SVG viewBox, Visio shape/stencil metadata instead of SVG path data).

## Repair

For a document that fails to open or appears corrupted: first just try opening it in OmniGraffle
(`validate-open`) — many "corrupt" files are actually a variant-detection miss (see
`references/file-formats.md`) rather than genuine damage. If it's a zip archive with a broken central
directory, or a data.plist with a structural error, that's the point where the direct plist-patch
fallback in `references/file-formats.md` applies: extract, fix the narrow structural problem, rebuild,
and validate exactly as for any other plist patch.
