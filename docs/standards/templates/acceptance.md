---
id: "01a2ba1e-995e-7ec5-ab01-85ab6700bf7a"
title: "Шаблон первичного AC Gherkin"
version: "0.1"
status: "Ready"
---

# Шаблон первичного AC Gherkin

Хранить один первичный сценарий в .feature. Связи перед тегом. Имена сценариев по предметному смыслу.

    Feature: F-EXAMPLE — возможность
      # Traces: FR-EXAMPLE-001
      @AC-EXAMPLE-001
      Scenario Outline: наблюдаемый результат
        Given вход "<input>"
        When выполнено действие
        Then результат равен "<result>"
        Examples:
          | case | input | result |
          | E-01 | a     | b      |

Добавлять нормальные, негативные, граничные и альтернативные примеры при применимости. Конкретные ID примеров отображать в pytest параметризации.
