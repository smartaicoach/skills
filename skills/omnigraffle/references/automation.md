# Native OmniGraffle automation

Prefer OmniGraffle's own automation surface over any hand-written parser whenever a document needs to
be created, changed, imported, exported, rendered, or validated. There are two surfaces, and the
installed version determines what each one exposes — confirm, don't assume.

## Two automation surfaces

1. **AppleScript** — OmniGraffle ships a scripting dictionary (an `.sdef`). This is the traditional
   surface: open/save/close documents, make new documents/canvases/graphics, read basic properties.
2. **Omni Automation (JavaScript)** — Omni's apps (OmniGraffle included) can run JavaScript against a
   richer object model (documents, canvases, layers, graphics, styles) via the `evaluate javascript`
   AppleScript command, when the dictionary exposes it. This surface is generally the deeper one for
   inventory-style walks and fine-grained edits; the AppleScript dictionary is generally the more
   reliable one for open/save/export/close.

Never call a command in either surface that hasn't been confirmed to exist for the installed version.

## Step 1: locate the application by bundle identifier

Don't assume "OmniGraffle" is the app name or that it lives in `/Applications`. Resolve it properly:

```bash
mdfind "kMDItemCFBundleIdentifier == 'com.omnigroup.OmniGraffle*'"
```

or, once a candidate path is known:

```bash
mdls -name kMDItemCFBundleIdentifier -name kMDItemVersion "<path>/OmniGraffle.app"
```

`scripts/omnigraffle_bridge.applescript application-info` wraps this: it resolves the path via
Spotlight metadata (falling back to `/Applications/OmniGraffle*.app` and
`~/Applications/OmniGraffle*.app` if Spotlight indexing is off), then reads the bundle's
`Info.plist` for `CFBundleIdentifier`, `CFBundleShortVersionString`, and `CFBundleVersion` (build).
Record all four — version and build both matter when reasoning about which features are present.

## Step 2: dump and read the scripting dictionary

```bash
sdef "<path>/OmniGraffle.app" > /tmp/omnigraffle.sdef.xml
```

Read the resulting XML (or convert with `sdp -fh` for a header-style view) and confirm, before relying
on any of them, whether the dictionary defines: `open`, `save`, `close`, `export`, `document`,
`canvas`, `layer`, `graphic`, and `evaluate javascript`. Different OmniGraffle major versions have
added and renamed elements of this dictionary over time — the `sdef` dump for the actually-installed
copy is the only trustworthy source, not memory of a past version.

`scripts/omnigraffle_bridge.applescript application-info` also greps the dumped `.sdef` for these
element/command names and reports which are present, so later steps in the same script know what they
can rely on without re-dumping.

## Step 3: prefer the native object model for edits

For creating or changing canvases, layers, shapes, lines, text, geometry, images, groups, and styles,
drive OmniGraffle's own object model rather than writing to `data.plist` directly:

- Simple structural operations (open a file, make a new document, make a new canvas, save, save a
  copy, close, export) — use AppleScript directly against the confirmed dictionary elements.
- Anything that needs to walk or mutate the graphic tree in detail (iterate every shape on a canvas,
  set a shape's text or fill, read a line's connected endpoints) — use `evaluate javascript` with a
  short Omni Automation JS snippet, since the JS object model is generally richer than the legacy
  AppleScript one. Keep each snippet narrow and single-purpose; have it return JSON (a string) so the
  AppleScript layer can hand back a clean result.

Let OmniGraffle serialize the final document in all of these cases — never assemble the plist by hand
after an automation call succeeds; the save/export command already wrote the authoritative bytes.

## Step 4: diagnostics on failure

Any automation call that fails should report, not swallow, the failure: the exact command attempted,
the AppleScript/JavaScript error message, and — if it looks capability-related — whether `sdef`
actually confirmed that command/element existed before it was attempted. A silent fallback to a
different method without saying so hides real limitations from the person relying on this skill.

## A compile-time gotcha worth knowing before editing the bridge

Confirmed empirically against OmniGraffle 7.25.3: `tell application <path-variable>` compiles fine
for plain AppleScript vocabulary (`open`, `save`, `close`, `make new document`, and even a plural
collection like `count of canvases of theDoc` or `repeat with d in documents`). It does **not**
compile for (1) custom multi-word commands such as `evaluate javascript ...`, or (2) an indexed
reference to an app-specific element class such as `canvas 1 of theDoc`. Both require the
dictionary to be resolvable against a *literal* tell target at compile time, which a variable can't
provide. `scripts/omnigraffle_bridge.applescript`'s `runInAppLiteral` handler exists specifically for
this: it builds a small script with the resolved app path baked in as a string literal and compiles
it fresh via `run script` at the moment it runs. Route any new operation that needs either pattern
through that helper rather than a plain `tell application appPath` block — the failure mode
otherwise is a **compile-time** error that breaks the entire script file, not just the one operation
(a single bad line anywhere in the file blocks every handler in it).

Also confirmed empirically: OmniGraffle's SVG import populates the canvas asynchronously after the
document window opens. Saving immediately after `open` can race ahead of that and produce a document
with zero graphics even though the source SVG had several — always confirm with a settle delay (or
poll the graphic count via `evaluate javascript`) before saving, and check the result count rather
than assuming the import landed.

## Version-aware behavior

Because dictionary contents and Omni Automation coverage differ by version:

- Always re-run `application-info` (or at least re-check its cached result) at the start of a session
  before assuming a capability.
- If a needed command is missing for the installed version, say so explicitly rather than
  approximating with a different, weaker command — e.g. don't silently substitute a rasterizing
  export for a vector one just because the vector command wasn't found; report that the vector path
  isn't available on this installed version and ask before flattening.
- If OmniGraffle's installed license doesn't support writing the requested output (rare, but the task
  spec calls this out explicitly as something to check for) — report it as a blocker rather than
  producing a degraded file and calling it done.

## `scripts/omnigraffle_bridge.applescript` operations

| Operation | What it does |
|---|---|
| `application-info` | Resolves path/version/build/bundle ID; dumps and greps the `.sdef`; reports confirmed capabilities |
| `open <path>` | Opens a document, returns its window/document reference info |
| `create` | Makes a new empty document (for from-scratch builds) |
| `save-copy <path> <output>` | Saves the open document to a new path without touching the original |
| `close <path>` | Closes a document (optionally without saving, for validation-only opens) |
| `reopen <path>` | Closes then reopens a document — used by the validation pass |
| `import-svg <svg-path> <output>` | Opens/imports an SVG and saves the result as native `.graffle` |
| `export-pdf \| export-png \| export-svg <path> <output>` | Exports the open document via OmniGraffle's own export |
| `inventory-native <path>` | Runs an Omni Automation JS snippet over the open document and returns a JSON summary (canvas/layer/graphic counts, names) straight from the live object model, independent of the plist-based inventory in `graffle_plist.py` |
| `validate-open <path>` | Opens, confirms no error dialog/exception, reports success/failure |

Call these through `scripts/grafflectl` for the common cases; call the `.applescript` file directly
(`osascript scripts/omnigraffle_bridge.applescript <operation> <args...>`) when a task needs an
operation `grafflectl` doesn't wrap yet.
