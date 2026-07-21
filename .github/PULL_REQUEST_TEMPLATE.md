## Summary

<!-- What does this PR add or change? -->

## Type of change

- [ ] New skill
- [ ] Update to an existing skill
- [ ] Documentation only (README, examples, templates)
- [ ] Other (describe above)

## Checklist (new or updated skill)

- [ ] Skill folder contains `SKILL.md` at its root (not nested in a subfolder)
- [ ] `SKILL.md` front matter includes `name` and a trigger-worded `description`
- [ ] Folder structure follows [CONTRIBUTING.md](../CONTRIBUTING.md) (`SKILL.md` + optional
      `references/` + optional `scripts/`)
- [ ] Skill is packaged as `skills/<name>.zip` with `SKILL.md` at the zip's root
- [ ] README.md skills table has a row for this skill (name, one-line purpose, Platform, download
      link)
- [ ] Platform requirements are documented (macOS-only vs. cross-platform, and any external
      app/SDK/service the skill depends on)
- [ ] Tested locally — scripts were actually run against a real (safe, original) input and produced
      the documented output
- [ ] No secrets, tokens, credentials, personal paths (e.g. `/Users/<name>/...`), real names, email
      addresses, or customer-proprietary/copyrighted content anywhere in the diff
- [ ] If applicable, added a short usage doc under `examples/<name>/` with small, original, safe
      sample inputs

## Notes for reviewers

<!-- Anything a reviewer should know: known limitations, follow-up work, platform-specific caveats -->
