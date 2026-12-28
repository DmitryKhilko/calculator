---
id: "01a2ba23-7c87-7ab0-9b9e-8724895fde32"
title: "Отчёт проверки Calculator"
version: "0.1"
status: "Ready"
---

# Отчёт проверки Calculator v0.1.0

Проверенная версия кода и конфигурации `4912b2afe24552ed519652c263d38b52b3dbdb1c` в ветке reference/calculator-v0.1. Исходный комплект `70eb18800afaeaf9af1c0d287cbf39c1680cad5b`. Отдельный коммит добавляет только этот отчёт и результаты. Код включён в main через [PR №1](https://github.com/DmitryKhilko/calculator/pull/1). Решение о приёмке остаётся за владельцем.

## Локальная проверка в Codex Cloud

Linux x86_64, Python 3.14.11, uv 0.13.15, Node 24.22.3, React 19.3.1, Vite 7.3.8, FastAPI 0.169.1, pytest 9.2.0, Playwright 1.66.1, Zensical 0.1.8, Docker 29.9.2. Штатная загрузка Chromium вернула HTTP 403 Domain forbidden. Использован системный Chromium 156.0.8078.79 через CALCULATOR_CHROMIUM.

| Проверка | Итог | Свидетельство |
|---|---|---|
| uv sync --locked, npm ci, npm run build | PASS | Оба lock-файла без изменений, собраны JS и CSS |
| pytest -q | PASS | 102 пройдено, 0 ошибок и пропусков. Отдельно 96 non-UI и 6 UI |
| Gherkin | PASS | Все 10 AC связаны с тестами. Examples служат источником значений |
| Chromium | PASS | 320×720 и 1280×800, Tab, стрелки, Enter, подписи, ожидание, восстановление, очистка, отсутствие cookie и web storage |
| trace_check.py check | PASS | 171 объект, 449 связей, регрессия изменения требования, кода и несуществующей ссылки |
| Zensical build --strict | PASS | Проверены пути внутренних ссылок и ресурсов с учётом префикса /calculator/ |
| Docker build и запуск | PASS | Временный PEM через BuildKit, UID 10001, без Node и средств тестирования. Healthy, health 200, UI и assets 200, add 0.3, subtract -5, validation_error 422 |
| Git push | PASS | После восстановления доступа ветка отправлена |
| GitHub Actions | PASS | [verification и container для ba99770](https://github.com/DmitryKhilko/calculator/actions/runs/52201934016), включая штатный Chromium |

Исправлено несоответствие FR-CALC-002 и DR-CALC-002. Нечитаемая кодировка и число из 5000 цифр давали HTTP 400. Две дополнительные проверки AC-CALC-002 сначала воспроизвели сбой, после исправления получили 422 с полем request. Остальные 100 проверок сохранены.

Новые результаты находятся в artifacts/verification/codex-tests.json. Исходный local-tests.json оставлен как историческое свидетельство. Реестр содержит 42 требования и ADR, 10 AC, 36 блоков кода, 24 тестовых блока и 59 файловых контекстов. Добавлены обработчик и параметризованный тест с 11 связями. Снимок Ready-candidate обновлён после анализа влияния и регрессии. SHA-256 выявляет изменения, но смысл зависимостей требует отдельной оценки.

Промышленная нагрузка, защита публичного сервиса, SLA, другие браузеры и внешнее нормативное соответствие не проверялись. Для последующих изменений проверяйте [запуски CI](https://github.com/DmitryKhilko/calculator/actions).
