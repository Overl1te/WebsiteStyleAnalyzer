# WebsiteStyleAnalyzer

Agent skill for evidence-based reverse engineering of website visual design, CSS and motion. It produces implementation-ready specifications for coding agents rather than a superficial screenshot description.

**Version 1.7.0** · [Русская документация](README.ru.md) · [Changelog](CHANGELOG.md)

## Features

- Inspect accessible client-side HTML, CSS, JavaScript, dynamically loaded modules and media assets.
- Extract authored, winning and computed CSS, complete font stacks, geometry, layout, components and responsive states.
- Inspect full pages, lazy loading, scene transitions, parallax and pinned horizontal scrolling, including effects not exposed as native browser animations.
- Produce `style-report.md`, `design-tokens.json` and `implementation-brief.md`, with evidence, motion acceptance tests and a structural coverage gate.

## Install for Codex

Clone the repository and copy the **inner skill directory** into your personal skills directory.

Windows (PowerShell):

```powershell
git clone https://github.com/Overl1te/WebsiteStyleAnalyzer.git
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force .\WebsiteStyleAnalyzer\website-style-analyzer "$HOME\.agents\skills\"
```

Linux / macOS:

```bash
git clone https://github.com/Overl1te/WebsiteStyleAnalyzer.git
mkdir -p ~/.agents/skills
cp -R WebsiteStyleAnalyzer/website-style-analyzer ~/.agents/skills/
```

For a project-local installation, copy the inner directory into the project's `.agents/skills/` instead. Update by pulling the repository and copying the skill again. Restart Codex if needed.

## Usage

```text
$website-style-analyzer
https://example.com
https://example.org
```

A URL list is sufficient. Additional instructions can narrow the scope or prioritize particular design aspects. A browser-capable agent is needed for reliable runtime measurements; the skill does not provide a browser connection itself. Incomplete evidence must be reported as PARTIAL or BLOCKED.

## Structure

- [SKILL.md](website-style-analyzer/SKILL.md): activation and workflow.
- [references/](website-style-analyzer/references): detailed protocols, report template and evaluation cases.
- [scripts/](website-style-analyzer/scripts): browser probes, source scanner and coverage validator.
- [tests/](website-style-analyzer/tests): pinned-scroll fixture and regression test.

## Local regression test

```bash
python -m pip install playwright
python -m playwright install chromium
python website-style-analyzer/tests/test_scroll.py
```

To check report structure:

```bash
python website-style-analyzer/scripts/check_coverage.py path/to/design-tokens.json
```

The structural validator does not certify visual fidelity. Browser evidence and manual coverage review remain mandatory.
