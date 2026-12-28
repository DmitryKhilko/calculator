---
id: "01a2ba1e-995e-71b8-9857-f54e1f6dc9d7"
title: "Критерии приёмки"
version: "0.1"
status: "Ready"
---

# Критерии приёмки

Первичные сценарии (скачиваемые Gherkin-файлы):

- [add.feature](../requirements/features/calc/add.feature) — AC-CALC-ADD-001, таблица ADD.
- [subtract.feature](../requirements/features/calc/subtract.feature) — AC-CALC-SUB-001, таблица SUB.
- [acceptance.feature](../requirements/features/calc/acceptance.feature) — AC-CALC-001–008, форма, ошибки, API, восстановление, адаптивность, ожидание и health.

| AC | Исполняемые проверки |
|---|---|
| AC-CALC-ADD-001 | tests/unit/test_domain.py::test_add, tests/api/test_api.py::test_add |
| AC-CALC-SUB-001 | test_subtract в domain и API |
| AC-CALC-001 | test_invalid_operand, test_additional_invalid, test_bad_operand |
| AC-CALC-002 | test_bad_request, test_no_input_leak, test_unreadable_json |
| AC-CALC-003 | test_calculation_and_clear |
| AC-CALC-004 | test_invalid_then_retry |
| AC-CALC-005 | test_network_then_retry |
| AC-CALC-006 | test_responsive_keyboard |
| AC-CALC-007 | test_health_and_independent_requests |
| AC-CALC-008 | test_pending |

Первичные числа таблиц Examples читаются тестами непосредственно из Gherkin (gherkin-official), pytest ids совпадают с case. Непараметризованные UI-сценарии реализованы как обычные pytest + Playwright. Gherkin — не генератор фактических ожидаемых значений. Связи и их версии в централизованном реестре.
