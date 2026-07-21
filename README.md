# Claude Code Skills

A collection of reusable [Claude Code](https://docs.claude.com/en/docs/claude-code) skills, distilled from patterns across dozens of real-world macOS, iOS, Electron, and backend projects. Each skill is packaged as a self-contained `.zip` containing a `SKILL.md` (and any supporting scripts) that Claude Code can load and execute.

## Installing a skill

1. Download the `.zip` for the skill you want (links in the table below).
2. Unzip it into your Claude Code skills directory:
   ```bash
   unzip <skill>.zip -d ~/.claude/skills/
   ```
3. Start (or restart) Claude Code — the skill is discovered automatically and triggers on the phrases listed in its `SKILL.md`.

## Skills

| Skill | Purpose | Download |
|---|---|---|
| **app-icon-generator** | Generate a 1024×1024 app icon programmatically with Python/Pillow — gradient background, symbol overlay, and every Apple icon size plus `Contents.json`. | [⬇ zip](app-icon-generator.zip) |
| **apple-compliance-check** | Prescan a macOS/iOS/Electron app for App Store rejection triggers — generate `PrivacyInfo.xcprivacy`, validate entitlements, and flag private-API usage before submission. | [⬇ zip](apple-compliance-check.zip) |
| **claude-cli-integration** | Add Claude CLI auto-discovery and subprocess execution to a Node.js/Electron app — binary path detection, JSON output parsing, and tool scoping. | [⬇ zip](claude-cli-integration.zip) |
| **document-based-app** | Build a SwiftUI document-based Mac app — `FileDocument`/`ReferenceFileDocument`, a `DocumentGroup` scene, a custom `UTType`, and file-type registration. | [⬇ zip](document-based-app.zip) |
| **electron-mas-scaffold** | Scaffold a new Electron app with a Mac App Store build target — entitlements, hardened runtime, DMG build, and a sign/upload script. | [⬇ zip](electron-mas-scaffold.zip) |
| **electron-vite-react** | Scaffold a new Electron + React 19 + Vite + TypeScript project with `contextBridge`, Tailwind CSS, and a clean IPC structure. | [⬇ zip](electron-vite-react.zip) |
| **glass-ui-theme** | Apply a glassmorphic design system to a SwiftUI or Electron/React app — `GlassTheme.swift` for SwiftUI, `glass-theme.css` for the web. | [⬇ zip](glass-ui-theme.zip) |
| **mcp-memory-server** | Stand up a local MCP memory server backed by Supabase for persistent project memory across Claude Code sessions. | [⬇ zip](mcp-memory-server.zip) |
| **menu-bar-app** | A SwiftUI macOS menu bar app template — `MenuBarExtra`, global hotkey registration, and launch-at-login support. | [⬇ zip](menu-bar-app.zip) |
| **nutanix-engagement** | Scaffold a customer engagement project — Flask pipeline, transcript processing, anti-hallucination validation, Mermaid diagrams, and as-built deliverables. | [⬇ zip](nutanix-engagement.zip) |
| **omnigraffle** | Read, inspect, create, edit, repair, render, validate, and convert OmniGraffle documents (`.graffle`/`.gtemplate`/`.gstencil`) and SVG/PDF/Visio formats. | [⬇ zip](omnigraffle.zip) |
| **on-device-llm** | Add `node-llama-cpp` on-device LLM inference to an Electron app — lazy loading, cached model, JSON-schema grammar, and configurable prompts. | [⬇ zip](on-device-llm.zip) |
| **piper-tts** | Add Piper/sherpa-onnx text-to-speech to a Mac or iOS app — ARM64 native binary, voice-model management, `AVAudioPlayer` playback, and auto-read mode. | [⬇ zip](piper-tts.zip) |
| **storekit-trial** | Add StoreKit 2 in-app purchases plus a time-limited free trial to a SwiftUI macOS/iOS app. | [⬇ zip](storekit-trial.zip) |
| **supabase-edge-functions** | Deploy and manage Supabase Edge Functions for receipt validation, license management, and user authentication. | [⬇ zip](supabase-edge-functions.zip) |
| **swiftui-app-scaffold** | Scaffold a SwiftUI macOS app for the Mac App Store — XcodeGen `project.yml`, entitlements, a glass theme, and the app entry point. | [⬇ zip](swiftui-app-scaffold.zip) |
| **xcodegen-project** | Generate and manage an XcodeGen `project.yml` for iOS/macOS SwiftUI apps — source paths, resources, build phases, framework linking, and multi-target setups. | [⬇ zip](xcodegen-project.zip) |

## Skill categories

- **macOS / SwiftUI apps** — `swiftui-app-scaffold`, `menu-bar-app`, `document-based-app`, `xcodegen-project`, `glass-ui-theme`, `app-icon-generator`
- **Electron apps** — `electron-mas-scaffold`, `electron-vite-react`, `on-device-llm`, `claude-cli-integration`
- **Monetization & backend** — `storekit-trial`, `supabase-edge-functions`, `mcp-memory-server`
- **On-device AI & voice** — `on-device-llm`, `piper-tts`
- **App Store readiness** — `apple-compliance-check`, `app-icon-generator`
- **Docs & diagramming** — `omnigraffle`, `nutanix-engagement`

## License

Released under the [MIT License](LICENSE).
