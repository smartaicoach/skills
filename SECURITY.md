# Security Policy

## Scope

This repository contains **documentation and local scripts** distributed as Claude Code / Claude
Co-Work skills. There is no hosted service, server, or API associated with this repo — skills run
locally, inside your own Claude Code / Co-Work environment, using your own credentials and
machine.

That said, a skill's scripts (e.g. shell, Python, or AppleScript helpers) are still code, and a
vulnerability report is welcome for anything that could cause a skill to behave unsafely — for
example, a script that could be tricked into writing outside its intended path, leaking data it
shouldn't touch, or executing unintended commands.

## Supported versions

This repo does not maintain multiple release branches or version numbers per skill. Security
fixes are applied to the latest version of each skill on the default branch. There is no
long-term-support version to request a backport for.

## Reporting a vulnerability

**Preferred:** if GitHub's private vulnerability reporting is enabled for this repository, use it:
repo **Security** tab → **Report a vulnerability**. This opens a private draft advisory visible
only to the maintainer until it's resolved.

**If that option isn't available:** open a regular GitHub issue with minimal detail (just enough
to confirm receipt) and ask the maintainer to follow up privately, or reach out via the
[@smartaicoach](https://github.com/smartaicoach) GitHub account. Please do not include exploit
details, credentials, or personal data in a public issue.

We don't have a fixed SLA, but reports are triaged as they come in. Thank you for reporting
responsibly.
