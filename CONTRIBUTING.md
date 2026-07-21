# Contributing

Thanks for considering a contribution to this skill library. This document is specific to *this*
repo's structure — read it before opening a PR.

## What belongs here

A **skill** for Claude Code / Claude Co-Work: a self-contained package that teaches Claude a
repeatable workflow, distributed as a `.zip` archive under `skills/`.

Skills tied to a single customer, private codebase, or proprietary asset don't belong here —
keep those in your own project. Everything in this repo must be safe to publish publicly.

## Expected skill folder structure

Before zipping, a skill is a folder like this:

```
my-skill/
├── SKILL.md              (required, at the folder root)
├── LICENSE.txt            (optional but recommended if you want attribution)
├── references/            (optional — longer docs SKILL.md links out to)
│   └── some-topic.md
└── scripts/                (optional — code the skill runs or tells Claude to run)
    └── helper.py
```

- `SKILL.md` **must** be at the root of the folder, not nested.
- `references/` holds material that would bloat `SKILL.md` if inlined — deep how-tos, format
  specs, checklists. `SKILL.md` should link to these rather than duplicate them.
- `scripts/` holds anything the skill actually runs (CLI wrappers, helper scripts). Scripts should
  be runnable on their own (correct shebang, `chmod +x` where relevant) and should fail loudly with
  a clear error rather than silently doing the wrong thing.

## `SKILL.md` requirements

`SKILL.md` needs YAML front matter with at least:

```yaml
---
name: my-skill
description: One sentence describing what this does and, implicitly, when Claude should reach for it.
---
```

The `description` is what Claude Code/Co-Work uses to decide when to trigger the skill, so it
should read like a trigger condition (what the user would ask for), not a marketing tagline. If
your skill has hard requirements (a specific OS, an installed app, a runtime), say so explicitly
near the top of the body, not just in this repo's README.

The body should cover, at minimum:
- What the skill does and does not do.
- Any non-negotiable safety rules (e.g. "never overwrite the source file").
- Step-by-step guidance for how Claude should use it, including exact commands where relevant.
- What "done" looks like — expected output, and how to verify it actually worked.

## How skills are distributed here

Each skill folder is zipped as `skills/<name>.zip` (the zip's contents are the folder's contents —
`SKILL.md` should be at the zip's root, not nested one level deeper). This is what the README's
download links point to.

If your skill benefits from being browsable on GitHub (linkable docs, a worked example), you may
*also* commit the unzipped folder under `skills/<name>/` — see `skills/omnigraffle/` for a
precedent. In that case, keep the zip and the folder in sync: the zip is still the canonical
install artifact.

## Licensing

By opening a PR, you agree your contribution is licensed under this repo's [MIT
License](LICENSE). If your skill folder includes its own `LICENSE.txt`, it should also be MIT (or
a license compatible with MIT) — don't bundle GPL, proprietary, or all-rights-reserved material.

## No secrets, no personal data

Before opening a PR, check your skill folder and any example files for:
- Absolute personal paths (e.g. `/Users/<name>/...`), real names, email addresses.
- API keys, tokens, credentials, or internal URLs/IPs.
- Copyrighted or customer-proprietary content (logos, screenshots of real customer data, etc.).

Scrub these out. Use placeholders (`<your-name>`, `~/path/to/project`) instead.

## Testing / validation expectations

A skill must actually work, not just read plausibly:

- If the skill has scripts, run them against a real (safe, original) input and confirm the output
  is what `SKILL.md` claims.
- If the skill depends on an external app or environment (e.g. `omnigraffle` requires the
  OmniGraffle app on macOS), document that requirement explicitly and describe how the skill
  behaves — and what it reports — when that dependency is missing.
- Don't claim a capability the skill hasn't actually been exercised against. If something is
  version-dependent or best-effort (for example: whether an imported SVG stays editable), say so
  rather than promising a guarantee you can't back up.

## Documentation expectations

Every new skill needs:

1. A row in the main [README.md](README.md) skills table: name, one-line purpose, a **Platform**
   classification (macOS-only vs. cross-platform), and a download link to `skills/<name>.zip`.
2. Optionally, a short usage doc under `examples/<name>/` if the skill benefits from a worked
   walkthrough with real commands (see `examples/omnigraffle/` for the pattern) — small, original,
   safe sample inputs only.

## Pull request process

1. Add your skill folder (zipped as `skills/<name>.zip`, and optionally also unzipped under
   `skills/<name>/` if you want it browsable).
2. Add the README table row described above.
3. Add an `examples/<name>/` doc if applicable.
4. Fill out the PR template completely — it includes a checklist covering folder structure,
   secrets/personal-data scanning, and local testing.
5. Open the PR against `main`. A maintainer will review for structure, accuracy, and safety before
   merging.
