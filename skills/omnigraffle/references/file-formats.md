# OmniGraffle file formats

An OmniGraffle document always centers on one logical payload — `data.plist` — but the extension
`.graffle` (and the template/stencil variants `.gtemplate`/`.gstencil`) does not tell you which of
five physical container shapes you're holding. Detect before you parse.

## The five variants

| # | Shape | Signature | How to confirm |
|---|---|---|---|
| 1 | Zip archive | Starts `50 4B 03 04` | `file <path>`; `unzip -l <path>` lists `data.plist` plus any `preview.png`/`QuickLook/` and asset files at or near the archive root |
| 2 | Finder package (directory) | It's a directory, not a file | `file <path>` reports a directory; `ls <path>` shows `data.plist` directly inside |
| 3 | Gzip-compressed flat plist | Starts `1F 8B` | `file <path>` reports gzip; `gzip -t <path>` validates it; `gzip -dc <path> \| plutil -p -` previews it |
| 4 | Uncompressed XML plist | Starts `<?xml` | `file <path>` reports XML; `plutil -p <path>` pretty-prints it |
| 5 | Binary plist | Starts `bplist00` | `file <path>` reports "Apple binary property list"; `plutil -p <path>` works directly (no conversion step needed) |

`scripts/grafflectl detect <input>` runs this decision tree for you and prints which variant it found,
so a human or another script can pick the matching path. `scripts/graffle_plist.py detect` is the
underlying implementation — it reads the first bytes, falls back to `file --mime-type`, and checks
for a directory, in that order, before returning a variant string.

**Never assume the variant from the file extension alone.** A `.graffle` saved with "save as package"
vs "save as file", or migrated from an older app version, can be any of the five.

## Extracting the payload

- **Zip archive**: `unzip <path> -d <tempdir>`. `data.plist` should be at the archive root, not nested
  in an extra folder — if it's not at the root, note that when rebuilding (see below).
- **Package directory**: it's already a directory; just read `<path>/data.plist` and whatever sits
  alongside it (previews, `image/` or similar asset subfolders — list the directory rather than
  assuming folder names).
- **Gzip flat plist**: `gzip -dc <path> > <tempdir>/data.plist`.
- **XML or binary plist**: already directly readable; copy it to `<tempdir>/data.plist` so downstream
  steps have one consistent path regardless of source variant.

`scripts/graffle_plist.py extract <input> <output-dir>` does all of this and always leaves you with
`<output-dir>/data.plist` plus any other extracted files, regardless of which variant it started from.

## `data.plist` — what's actually inside

OmniGraffle's plist schema has stayed conceptually stable across versions but is not a small, fixed
API — treat what follows as a map for orientation, not a hardcoded parsing contract. **Always
introspect the real dictionary you loaded rather than assuming a key exists.** `graffle_plist.py`
walks the structure defensively (`.get()` with fallbacks, `try/except` around anything that assumes a
particular shape) for exactly this reason.

Commonly present top-level keys:

- `ApplicationVersion` / `GraphDocumentVersion` / `CreationDate` / `ModificationDate` — document and
  app version/provenance metadata.
- `Sheets` — the array of canvases. Each entry (a "Sheet") typically carries `SheetTitle`, `Frame` or
  `CanvasSize`/`CanvasOrigin`, `GraphicsList` (or nested per-layer graphics), and `Layers` describing
  layer order/name/visibility/lock state/print state.
- `GraphicsList` — an array of graphic dictionaries. Each carries a `Class` key that names its kind —
  commonly `ShapedGraphic`, `LineGraphic`, `Group`, `TableGroup`, `SolidGraphic`, or similar — plus
  `Bounds` (position/size, often as a string like `"{{x, y}, {w, h}}"`), `Rotation`, `Style`
  (fill/stroke/font/shadow), `UserInfo` (custom user data), and, for text-bearing graphics, a `Text`
  dictionary holding the run(s) of styled text.
- Lines carry endpoint/connection info instead of a single `Bounds` — look for keys describing head
  and tail points and, when connected to another graphic, an `ID` reference into that graphic plus a
  magnet index.
- Groups nest another `Graphics` array inside the group's own dictionary; walk recursively.
- Images reference an external or embedded asset by filename/ID — cross-check that filename against
  what actually extracted alongside `data.plist`.
- IDs: most graphics carry a numeric or string `ID` used for cross-references (line endpoints, group
  membership) — preserve these exactly on any edit; regenerating IDs breaks connections.

When building an inventory, prefer walking every dictionary/array generically (collect `Class`
counts, collect all `ID`s referenced vs defined, collect all text runs) over hardcoding paths like
`plist["Sheets"][0]["GraphicsList"]` — that breaks the moment a document's shape differs slightly.

## Typed JSON: representing a plist losslessly

Plists carry types JSON can't express natively: raw binary data and native dates (JSON only has
strings, numbers, booleans, null, arrays, objects). If a JSON representation is genuinely needed
(for producing a concise inventory, or for the narrow plist-patch fallback), encode with explicit
markers so the round trip is lossless and verifiable:

```json
{"__plist_type__": "data", "base64": "<...>"}
{"__plist_type__": "date", "iso8601": "2026-07-21T12:00:00Z"}
```

Every other plist type maps directly: dict → object, array → array, string → string, bool → bool,
int/float → number (note the distinction between int and float is preserved separately — see
`graffle_plist.py`'s `__plist_type__: "real"` marker for floats that would otherwise round-trip as
JSON numbers indistinguishably from ints).

`scripts/graffle_plist.py plist-to-typed-json` and `typed-json-to-plist` implement this pair. After
any round trip, run `compare-structure` (or `graffle_plist.py validate`) to confirm semantic equality
— same keys, same types, same values, same array order — before trusting the JSON as anything more
than a read-only summary.

**The typed JSON is never the authoritative document.** It exists to let a plist be inspected or
narrowly patched; the authoritative artifact is always the plist (and, once OmniGraffle has touched
it, the document OmniGraffle wrote).

## Direct plist patching (controlled fallback only)

Reach for this only when native OmniGraffle automation (see `references/automation.md`) genuinely
cannot expose the property that needs to change. Procedure:

1. Extract to a temp workspace (`graffle_plist.py extract`).
2. Parse `data.plist` with `plistlib.load()` (or `plutil -convert xml1 -o -` if you need to eyeball it
   first).
3. Apply the smallest possible, deterministic change — a single key's value, not a restructuring.
4. Leave every other key, every asset file, and every filename untouched.
5. Serialize back with `plistlib.dump()`, matching the original plist format (`FMT_XML` or
   `FMT_BINARY`) unless there's a reason to change it.
6. If the source was a zip archive: rebuild it with `data.plist` and assets at the **archive root**,
   not inside an extra enclosing folder (`zip -j` from inside the temp dir, or `ditto -c -k --sequesterRsrc --keepParent` only if the original truly had a top-level folder — check what `unzip -l`
   showed on the original before deciding).
7. Test archive integrity (`unzip -t` or `zip -T`) before handing it to OmniGraffle.
8. Open the provisional result in OmniGraffle, save it, close it, reopen it, and render it — per
   `references/validation.md`. A plist patch that OmniGraffle won't open is not a fix.
