# WebsiteStyleAnalyzer

Навык для ИИ-агентов, который анализирует визуальное оформление сайтов, исходный код и динамические взаимодействия и формирует спецификацию для воспроизведения стилистики.

**Версия 1.7.0** · [English](README.md) · [История изменений](CHANGELOG.md)

## Возможности

- Анализ HTML, CSS, JavaScript, динамических модулей и медиа.
- Извлечение точных CSS-свойств, каскада, шрифтов, геометрии и адаптивных состояний.
- Исследование полной страницы, ленивой загрузки, переходов между сценами, параллакса и закреплённой горизонтальной прокрутки.
- Формирование `style-report.md`, `design-tokens.json` и `implementation-brief.md` с доказательствами и критериями приёмки.

## Установка в Codex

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

Для установки в отдельный проект скопируй внутреннюю папку `website-style-analyzer` в `.agents/skills/` проекта. Для обновления выполни git pull в клонированном репозитории и повтори копирование. При необходимости перезапусти Codex.

## Использование

```text
$website-style-analyzer
https://example.com
```

Дополнительные инструкции необязательны. Можно передать несколько ссылок и назначить приоритеты. По умолчанию навык выполняет полный анализ, а не создаёт сайт.

Для достоверного исследования динамики необходим управляемый браузер с возможностью выполнять JavaScript и делать скриншоты. Сам навык браузер не предоставляет. При недостатке доказательств результат маркируется PARTIAL/BLOCKED.

## Проверка

```bash
python -m pip install playwright
python -m playwright install chromium
python website-style-analyzer/tests/test_scroll.py
python website-style-analyzer/scripts/check_coverage.py path/to/design-tokens.json
```

Структурная проверка не заменяет фактический анализ движения и проверку визуального соответствия в браузере.
