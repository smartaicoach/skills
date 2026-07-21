# Validation

A task that creates, edits, imports, exports, or repairs an OmniGraffle document is not complete
until every applicable item below has actually been checked in this session — not assumed, not
inferred from the operation "probably" having worked.

## Completion checklist

- The output file exists at the requested path.
- The source file is unchanged (compare mtime/hash to before the operation if there's any doubt).
- The output is structurally valid for its container variant (see `references/file-formats.md`):
  - Zip-based outputs pass archive integrity (`unzip -t` / `zip -T`).
  - `data.plist` parses without error (`plutil -p` or `plistlib.load()`).
  - Every asset the plist references by filename actually exists in the extracted/packaged output.
- OmniGraffle opens the output without an error dialog or exception
  (`omnigraffle_bridge.applescript validate-open`).
- OmniGraffle can save the output (a save-copy or in-place save completes without error).
- The document closes successfully.
- The saved document reopens successfully — this is the step that catches a save that silently wrote
  something OmniGraffle itself can't reload.
- Every relevant canvas renders successfully (`grafflectl render`, or an export that covers every
  canvas).
- Canvas count and canvas dimensions match what was expected (the source SVG/Visio/plan, or the
  pre-edit document for a modification).
- Layer count, names, order, and visibility match what was expected.
- Text content is correct (spot-check against the source/inventory, not just "a Text key is present").
- Connections (lines to shapes, via ID + magnet) are intact — no dangling references to an ID that no
  longer exists.
- No graphics are missing, and none moved unintentionally (bounds should match source/expected
  layout within reason).
- No clipping or font substitution is left undocumented — if either happened, it's named in the
  completion report, not silently absorbed.
- No unexpected flattening occurred (a document that should have editable shapes didn't collapse into
  one opaque graphic) — if it did, that's reported, not hidden.
- A second reopen-and-render succeeds **after the final save** — i.e. the validation isn't just run
  once before the last fix; it's re-run after every fix until it passes clean.

## When OmniGraffle genuinely can't validate something

If OmniGraffle isn't installed, or the installed license can't perform a needed operation (e.g. can't
save a particular export format), inspection-only work can still proceed using
`scripts/graffle_plist.py` (no app required) — but say plainly, in the completion report, that native
validation (open/save/close/reopen/render) did not happen and why. Never report "validated" when only
structural (plist-level) checks ran.

## Completion report format

End every task that touched a document with a report covering:

```
Source path:
Output path:
Backup path (if a backup was made instead of an explicit output path):
OmniGraffle version used (name, version, build, bundle ID):
Writing/import method (native automation command(s), or plist-patch fallback and why):
Objects remain editable: yes / no / partially — <detail>
Canvas count:
Layer count:
Graphic count:
Embedded asset count:
Structural validation result: pass / fail — <detail>
Reopen test result: pass / fail / not run — <why, if not run>
Render validation result: pass / fail / not run — <why, if not run>
Confirmed limitations: <anything from the checklist above that didn't fully pass, stated plainly>
```

Don't omit a field because it's inconvenient — a "Confirmed limitations" entry is expected and normal
for anything nontrivial; an empty one only if nothing was found.

## Inspection-only tasks

Pure inspection (reading, extracting, building an inventory) doesn't require opening OmniGraffle at
all — `scripts/graffle_plist.py` can detect, extract, and inventory a document without the
application installed. For inspection-only work, the completion report can drop the
open/save/close/reopen/render fields and instead confirm: the input was correctly detected (which of
the five variants), the inventory was built without errors, and every count/summary reported was
actually read from the file rather than estimated.
