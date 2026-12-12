# Формат design-tokens.json

Это внутренний переносимый JSON-формат навыка, не заявление о соответствии стороннему стандарту. Создавай валидный JSON без комментариев и многоточий. Ниже структурный пример, в котором значения специально не заполнены; при реальном анализе заполни наблюдениями. Расширяй объект `tokens` фактическими семантическими ролями. Каждый leaf-токен должен иметь `value`, `status`, `source` (ID источника с уточнением) и при необходимости `notes`. `unknown` требует `null`, `estimated` допускает диапазон или описание. `measured` требует конкретного источника. Сохраняй CSS-единицы, цветовые форматы и массивы значений. Не усредняй варианты для разных viewport/тем/состояний: используй отдельные ключи либо variants.

```json
{
  "formatVersion": 1,
  "sources": [],
  "profiles": [
    {
      "id": "reference-a",
      "label": "Название референса",
      "tokens": {
        "colors": {
          "background": {"value": null, "status": "unknown", "source": null},
          "surface": {"value": null, "status": "unknown", "source": null},
          "textPrimary": {"value": null, "status": "unknown", "source": null},
          "accent": {"value": null, "status": "unknown", "source": null}
        },
        "typography": {
          "body": {"value": null, "status": "unknown", "source": null},
          "h1": {"value": null, "status": "unknown", "source": null}
        },
        "radius": {
          "card": {"value": null, "status": "unknown", "source": null},
          "button": {"value": null, "status": "unknown", "source": null}
        },
        "spacing": {},
        "layout": {},
        "borders": {},
        "shadows": {},
        "effects": {},
        "media": {},
        "motion": {},
        "breakpoints": {},
        "components": {}
      },
      "variants": []
    }
  ],
  "synthesis": null
}
```

- `sources`: объекты с `id`, `location` (URL/путь/идентификатор скриншота), `method`, `scope` (страница, viewport, тема и состояние, если известны).
- `profiles`: независимый набор на каждый сайт. Не используй значения `proposed` внутри профиля исходного сайта.
- `variants`: объекты с `condition` (например, viewport, тема, состояние компонента) и `tokens` в той же структуре, только отличающиеся значения.
- Для typography `value` может быть объектом `family`, `fallback`, `size`, `weight`, `lineHeight`, `letterSpacing`, `transform`; если поля имеют разную достоверность, сделай отдельные leaf-токены для каждого поля. Для компонента используй вложенные leaf-токены для размеров, padding, цветов и состояний. Для градиентов, теней, анимаций можно хранить CSS-совместимые строки с единицами, когда они известны.
- `synthesis`: null при отсутствии синтеза или объект с `strategy`, `tokens` (та же схема), `decisions` (массив объектов с `property`, `reason`, `origin`). Любое выбранное новое значение маркируй `proposed` с источником вдохновения или null, если его нет. Не путай выбранный исходный токен с новым предположением.

Проверяй, что все ненулевые ID источников разрешаются, unknown не содержит значения, JSON парсится и факты совпадают с Markdown-отчётом. Если часть категорий невозможно исследовать, оставь их пустыми или явно unknown и объясни в отчёте.

## Структурированные motion-токены

В `tokens.motion` используй ключи конкретных эффектов. Каждый отдельный параметр — leaf-токен по общей схеме. Применимые поля: `kind`, `trigger`, `scrollContainer`, `scrollStart`, `scrollEnd`, `progressMapping`, `keyframes`, `duration`, `delay`, `easing`, `stagger`, `pin`, `snap`, `repeat`, `reverse`, `layers`, `mobileBehavior`, `reducedMotion`. `keyframes.value` может быть массивом объектов с `progress` (0–1 локального диапазона) или `timeMs` (от триггера) и свойствами слоёв; разделяй значения разной достоверности на самостоятельные токены или кадры. Не записывай вымышленные числовые точки; если измерений нет, используй качественное описание со статусом estimated либо unknown/null. Источник должен идентифицировать соответствующий кадр, селектор или фрагмент исходников. Не приписывай duration скролл-зависимому эффекту без независимого временного компонента. Для каждого эффекта фиксируй условия viewport и направления через variants или отдельные параметры.

### Контракт передачи

Используй стабильные ключи `M-001`, `M-002` и т. д., совпадающие с отчётом и brief. В профиле фиксируй измеренные/оценочные факты; приоритет и выбор для нового сайта — proposed в `synthesis`, либо в отдельном верхнеуровневом `motionHandoff` (метаданные передачи, не факты исходного сайта). `motionHandoff` содержит `effects` — массив объектов с `id`, `profileId`, `priority` (`P0`/`P1`/`P2`), `selected` (boolean), `selectionReason`, `evidenceCoverage` (`observed`/`source_only`/`partial`/`unverified`/`not_applicable`), `targetScope`, `acceptanceTest` (объект `preconditions`, `actions`, `expected`, `failureConditions`, `evidenceRefs`) и `implementationStatus` (`not_started` при анализе). Не дублируй ID неоднозначно между профилями. `acceptanceTest` содержит конкретные проверяемые действия и результаты, а не только название эффекта. Это расширение обратно совместимо: существующие `tokens.motion` остаются по leaf-схеме. При непроверенном motion оставь неизвестные значения null и явно укажи coverage; пустой объект сам по себе не означает отсутствие анимаций.

## Точный CSS и типографика

Добавь верхнеуровневый `cssFidelity` (обратно совместимое расширение) с `coverage` (по профилю/странице/viewport: обнаруженные и исследованные варианты, список пропусков и доступные методы) и `specimens` (массив объектов). Каждый specimen содержит `id` (S-ID), `profileId`, `role`, `locator`, `conditions` (viewport, theme, locale, state, pseudo, motionPhase если применимо), `properties` (объект с ключами CSS-свойств), `geometry` (leaf-токены), `fontFaces` и `renderedFonts` (leaf-токены для применимых текстовых узлов), `selected`, `acceptanceTests`, `verificationStatus` (not_tested при анализе). Каждый property хранит `authored` (leaf-токен с исходным объявлением или списком конкурирующих объявлений), `winning` (leaf-токен с объектом declaration, selector, important, conditions, sourceLocation; при неизвестном победителе null), `resolved` (leaf-токен с фактическим CSS значением). Неизвестные значения null. Не смешивай исходное объявление и computed/resolved. У `font-family` сохраняй всю упорядоченную цепочку как CSS-совместимую строку, а не одно название; `renderedFonts` отдельно хранит данные фактического рендера или unknown. Не объявляй сведения о загруженном лице измерением rendered font. Все source ID должны разрешаться в sources. `acceptanceTests` задаёт ожидаемые свойства и сопоставимые условия; proposed альтернативы отделены от исходных фактов. В реализации фиксируй expected/actual, результат и причину расхождения; не записывай passed до браузерной проверки.

## Дополнение v1.5: coverageGate
Обязателен объект coverageGate по coverage-gate.md. Пустые применимые категории допустимы только в PARTIAL/BLOCKED. Запускай scripts/check_coverage.py; наличие структуры не доказывает визуальное покрытие.


## v1.6: sourceAnalysis

Верхнеуровневый `sourceAnalysis` обязателен: объект с `profiles` (массив по каждому `profiles[].id`). Каждый элемент: `profileId`, `resources` (массив объектов `id`, `kind` = html/css/javascript/asset/config/map/other, `location` без секретов, `status` = reviewed/partial/blocked/not_applicable, `relevant` boolean, `evidenceRefs`, `reason` при любом исключении; `sceneIds`, `localPath`, `sha256` при наличии), `categories` (html, css, javascript, assets, runtimeMapping; каждая строка `status` covered/not_applicable/partial/blocked, `evidenceRefs`, `reason` для не-covered), `mappings` (массив `id` = M-ID или S-ID, `kind` = motion/css, `status`, `mechanism` непустое описание, `sourceRefs`, `runtimeRefs`, `reason` если не covered). `sourceRefs` и `runtimeRefs` — конкретные ссылки на исходные фрагменты/позиции и наблюдения, не только URL сайта. Каждый обязательный выбранный M-ID/S-ID присутствует в mappings своего профиля. Релевантный ресурс должен быть reviewed для READY; исключения объясняются, а невозможность доступа блокирует READY. Категория not_applicable не означает недоступность. См. source-analysis.md. Схема дополняет, а не заменяет coverageGate, motionHandoff и cssFidelity.


## Дополнение v1.7

Обязателен [scroll-choreography.md](scroll-choreography.md): отдельная инвентаризация scroll-driven layout, проход каждой сцены до выхода и назад, сравнение runtime-состояний даже без native animations, `scrollChoreography` ledger, согласование кандидатов и M-ID. Включай формулу/пороги/координатную базу и результаты в отчёт, JSON и brief. Regression: четыре панели внутри sticky viewport, вертикальный ввод перемещает горизонтальную ленту, мобильный и reduced-motion fallback.
