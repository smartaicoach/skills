<div align="center">

# 🧩 Claude Code Skills

**Reusable, production-tested skills for [Claude Code](https://docs.claude.com/en/docs/claude-code)**

Drop-in `.zip` packages that teach Claude Code how to scaffold apps, ship to the App Store, add on-device AI, and more — distilled from patterns across dozens of real macOS, iOS, Electron, and backend projects.

[![Skills](https://img.shields.io/badge/skills-17-8A2BE2?style=flat-square)](#-skills)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-compatible-6E56CF?style=flat-square&logo=anthropic&logoColor=white)](https://docs.claude.com/en/docs/claude-code)
[![License](https://img.shields.io/github/license/smartaicoach/skills?color=2563eb&style=flat-square)](LICENSE)
[![Stars](https://img.shields.io/github/stars/smartaicoach/skills?style=flat-square&color=f59e0b)](https://github.com/smartaicoach/skills/stargazers)

</div>

---

## 📖 Contents

- [What is this?](#-what-is-this)
- [Quick start](#-quick-start)
- [Skills](#-skills)
- [Skill categories](#-skill-categories)
- [How skills work](#-how-skills-work)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ What is this?

Each **skill** is a small, self-contained package — a `SKILL.md` plus any supporting scripts — that Claude Code loads on demand and triggers on natural-language phrases (e.g. *"scaffold a new Electron MAS app"*). Skills let you hand Claude Code battle-tested workflows instead of re-explaining them every session.

This repo ships **17 skills** as individual `.zip` archives so you can grab exactly the ones you need.

## 🚀 Quick start

```bash
# 1. Download a skill archive (see the table below), then:
unzip <skill>.zip -d ~/.claude/skills/

# 2. Restart Claude Code — the skill is auto-discovered.
# 3. Trigger it with the phrases listed in its SKILL.md.
```

> **Tip:** Skills live in `~/.claude/skills/` and are available across every project on your machine.

## 📦 Skills

| Skill | Purpose | Download |
|---|---|:---:|
| **app-icon-generator** | Generate a 1024×1024 app icon programmatically with Python/Pillow — gradient background, symbol overlay, and every Apple icon size plus `Contents.json`. | [⬇](skills/app-icon-generator.zip) |
| **apple-compliance-check** | Prescan a macOS/iOS/Electron app for App Store rejection triggers — generate `PrivacyInfo.xcprivacy`, validate entitlements, and flag private-API usage. | [⬇](skills/apple-compliance-check.zip) |
| **claude-cli-integration** | Add Claude CLI auto-discovery and subprocess execution to a Node.js/Electron app — binary path detection, JSON parsing, and tool scoping. | [⬇](skills/claude-cli-integration.zip) |
| **document-based-app** | Build a SwiftUI document-based Mac app — `FileDocument`/`ReferenceFileDocument`, a `DocumentGroup` scene, a custom `UTType`, and file-type registration. | [⬇](skills/document-based-app.zip) |
| **electron-mas-scaffold** | Scaffold an Electron app with a Mac App Store build target — entitlements, hardened runtime, DMG build, and a sign/upload script. | [⬇](skills/electron-mas-scaffold.zip) |
| **electron-vite-react** | Scaffold an Electron + React 19 + Vite + TypeScript project with `contextBridge`, Tailwind CSS, and a clean IPC structure. | [⬇](skills/electron-vite-react.zip) |
| **glass-ui-theme** | Apply a glassmorphic design system to SwiftUI or Electron/React — `GlassTheme.swift` for SwiftUI, `glass-theme.css` for the web. | [⬇](skills/glass-ui-theme.zip) |
| **mcp-memory-server** | Stand up a local MCP memory server backed by Supabase for persistent project memory across Claude Code sessions. | [⬇](skills/mcp-memory-server.zip) |
| **menu-bar-app** | A SwiftUI macOS menu bar app template — `MenuBarExtra`, global hotkey registration, and launch-at-login support. | [⬇](skills/menu-bar-app.zip) |
| **nutanix-engagement** | Scaffold a customer engagement project — Flask pipeline, transcript processing, anti-hallucination validation, Mermaid diagrams, and as-built deliverables. | [⬇](skills/nutanix-engagement.zip) |
| **omnigraffle** | Read, inspect, create, edit, repair, render, validate, and convert OmniGraffle documents (`.graffle`/`.gtemplate`/`.gstencil`) and SVG/PDF/Visio formats. | [⬇](skills/omnigraffle.zip) |
| **on-device-llm** | Add `node-llama-cpp` on-device LLM inference to an Electron app — lazy loading, cached model, JSON-schema grammar, and configurable prompts. | [⬇](skills/on-device-llm.zip) |
| **piper-tts** | Add Piper/sherpa-onnx text-to-speech to a Mac or iOS app — ARM64 native binary, voice-model management, `AVAudioPlayer` playback, and auto-read mode. | [⬇](skills/piper-tts.zip) |
| **storekit-trial** | Add StoreKit 2 in-app purchases plus a time-limited free trial to a SwiftUI macOS/iOS app. | [⬇](skills/storekit-trial.zip) |
| **supabase-edge-functions** | Deploy and manage Supabase Edge Functions for receipt validation, license management, and user authentication. | [⬇](skills/supabase-edge-functions.zip) |
| **swiftui-app-scaffold** | Scaffold a SwiftUI macOS app for the Mac App Store — XcodeGen `project.yml`, entitlements, a glass theme, and the app entry point. | [⬇](skills/swiftui-app-scaffold.zip) |
| **xcodegen-project** | Generate and manage an XcodeGen `project.yml` for iOS/macOS SwiftUI apps — source paths, resources, build phases, framework linking, and multi-target setups. | [⬇](skills/xcodegen-project.zip) |

## 🗂 Skill categories

| Category | Skills |
|---|---|
| 🍎 **macOS / SwiftUI apps** | `swiftui-app-scaffold` · `menu-bar-app` · `document-based-app` · `xcodegen-project` · `glass-ui-theme` · `app-icon-generator` |
| ⚡ **Electron apps** | `electron-mas-scaffold` · `electron-vite-react` · `on-device-llm` · `claude-cli-integration` |
| 💳 **Monetization & backend** | `storekit-trial` · `supabase-edge-functions` · `mcp-memory-server` |
| 🧠 **On-device AI & voice** | `on-device-llm` · `piper-tts` |
| ✅ **App Store readiness** | `apple-compliance-check` · `app-icon-generator` |
| 📐 **Docs & diagramming** | `omnigraffle` · `nutanix-engagement` |

## 🔧 How skills work

A skill is just a folder containing a `SKILL.md`. The front matter describes **when** Claude Code should use it (trigger phrases) and the body describes **how** — steps, code templates, and scripts. When you unzip a skill into `~/.claude/skills/`, Claude Code indexes it automatically and invokes it whenever your request matches its triggers. No configuration required.

Learn more in the [Claude Code skills documentation](https://docs.claude.com/en/docs/claude-code).

## 🤝 Contributing

Issues and pull requests are welcome. If you'd like to add a skill, package it as `<skill-name>.zip` (containing a `SKILL.md` at its root) and open a PR that also adds a row to the table above.

## 📄 License

Released under the [MIT License](LICENSE).
