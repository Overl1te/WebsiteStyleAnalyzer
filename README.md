# WebsiteStyleAnalyzer

Agent Skill for reverse-engineering website design, CSS fidelity, motion and complex scroll interactions.

> **Publication in progress:** the repository is not yet a complete installable copy of v1.7.0. The remaining reference files, scripts and regression fixtures must be added from the original archive before installation.

## Features

- Inspect client-side HTML, CSS, JavaScript and loaded resources.
- Extract exact computed and authored CSS, font stacks and component geometry.
- Inspect complete pages, lazy loading, scene transitions and responsive layouts.
- Detect scroll-driven motion, pinned horizontal scrolling, parallax and dynamic visual states, even without native animations.
- Produce `style-report.md`, `design-tokens.json` and `implementation-brief.md` with evidence and acceptance tests.

## Installation (once the full source tree is published)

Clone this repository into your personal Codex skills directory.

Windows (PowerShell):

```powershell
git clone https://github.com/Overl1te/WebsiteStyleAnalyzer.git "$HOME\.agents\skills\website-style-analyzer"
```

Linux/macOS:

```bash
git clone https://github.com/Overl1te/WebsiteStyleAnalyzer.git ~/.agents/skills/website-style-analyzer
```

## Usage

```text
$website-style-analyzer
https://example.com
```

Add more references or specify priorities as needed. A full analysis is the default. A browser-capable agent is required for reliable runtime measurements; the skill itself does not provide a browser.

Русская документация: [README.ru.md](README.ru.md).
