# Calculator — эталонный веб-калькулятор

Версия продукта **0.1.0** · Методология **sdlc-platform v0.2** · Статус: кандидат на приёмку владельцем продукта (Ready, не Approved).

Calculator — самостоятельное учебное веб-приложение и эталонный продукт для практической проверки Specification-first разработки. От продуктового брифа до исходного кода, автотестов и эксплуатационной документации инженерные артефакты связаны устойчивыми идентификаторами; их изменения контролируются SHA-256. Приложение можно запускать и сопровождать независимо от наличия sdlc-platform или LLM.

## Возможности первой версии

- Сложение и вычитание двух десятичных чисел, включая отрицательные и нуль.
- Точные вычисления Python Decimal без двоичного округления.
- Адаптивный русскоязычный интерфейс и REST API.
- До 12 целых и 6 дробных цифр в каждом операнде. В интерфейсе допустимы точка и запятая, в API — точка и строковое представление.
- Понятные ошибки ввода и возможность повторного расчёта.
- Нет регистрации, базы данных, истории и постоянного хранения операндов или результатов.

Умножение, деление и остальные операции будут добавляться как отдельные изменения в последующих версиях.

## Технологии и устройство

| Область | Технологии |
|---|---|
| Сервер и домен | Python 3.14.11, FastAPI, Uvicorn, Decimal, uv |
| Интерфейс | React, JavaScript, Vite |
| Тестирование | pytest, Gherkin (первичные AC), Playwright (data-testid) |
| Документация | Markdown, Zensical |
| Поставка и контроль | Git, Docker, GitHub Actions, SHA-256 |

Архитектура простая: React отправляет строковые значения по REST; сервер проверяет контракт и делегирует вычисление Decimal-домену. Один Docker-образ содержит готовые статические файлы React и сервер Python. Отдельный сервер frontend, БД и контейнеры зависимостей для запуска не нужны.

## Развертывание и запуск через Docker (рекомендуется)

Требования: Docker Engine или Docker Desktop, доступ к базовым образам и реестрам зависимостей. Команды выполняются из корня репозитория Calculator.

### 1. Получение исходников

    git clone https://github.com/DmitryKhilko/calculator.git
    cd calculator

Использовать ветку или commit с версией 0.1.0. До приёмки рабочая версия может находиться в отдельной ветке reference/calculator-v0.1.

### 2. Сборка

    docker build -t calculator:0.1.0 .

Если сеть использует собственный доверенный центр сертификации, передайте полный набор доверенных CA в формате PEM только на время сборки через BuildKit.

    docker build --secret id=ca,src=/etc/ssl/certs/ca-certificates.crt -t calculator:0.1.0 .

Multi-stage Dockerfile собирает интерфейс, устанавливает зависимости Python по lock-файлу и формирует runtime-образ. Секреты, БД и конфигурационные файлы окружения не требуются.

### 3. Запуск

    docker run --rm -p 127.0.0.1:8000:8000 calculator:0.1.0

Открыть [http://127.0.0.1:8000](http://127.0.0.1:8000). Контейнер слушает 8000; публикация на loopback не выставляет приложение в Интернет. Остановить — Ctrl+C.

Для фонового запуска:

    docker run -d --name calculator -p 127.0.0.1:8000:8000 calculator:0.1.0
    docker ps
    docker logs calculator
    docker stop calculator
    docker rm calculator

Если порт 8000 занят, например, задать -p 127.0.0.1:8080:8000 и открыть порт 8080.

### 4. Проверка запуска

    curl --fail http://127.0.0.1:8000/api/v1/health

Ожидается HTTP 200, JSON {"status":"ok"}. В браузере выполнить 0,1 + 0,2 (результат 0.3), затем 2 − 7 (результат -5).

## Локальный запуск для разработки (без Docker)

Нужны Git, uv 0.13.15, Node.js 22.12+ (рекомендуется Node.js 24) и npm. Python устанавливается через uv. Из корня проекта:

    uv python install 3.14.11
    uv sync --locked
    npm --prefix frontend ci
    npm --prefix frontend run build
    uv run --locked uvicorn calculator.main:app --host 127.0.0.1 --port 8000

Открыть http://127.0.0.1:8000. Frontend собирается в frontend/dist, FastAPI обслуживает его из этого каталога (или из каталога, указанного переменной CALCULATOR_UI_DIR). При изменениях frontend повторно выполнить сборку.

Режим разработки с hot reload: в одном терминале запустить uvicorn с --reload на 8000, во втором npm --prefix frontend run dev. Vite передаёт /api на локальный backend; открыть адрес, указанный Vite в терминале.

## REST API

| Метод и путь | Назначение |
|---|---|
| POST /api/v1/calculate | Выполнить одну операцию add или subtract |
| GET /api/v1/health | Проверить доступность сервера |
| GET /openapi.json | Машиночитаемая схема OpenAPI |
| GET /docs | Интерактивная документация REST API |

Пример сложения:

    curl --fail -H "Content-Type: application/json" \
      -d '{"operation":"add","left":"0.1","right":"0.2"}' \
      http://127.0.0.1:8000/api/v1/calculate

Ответ HTTP 200: {"result":"0.3"}.

Пример вычитания:

    curl --fail -H "Content-Type: application/json" \
      -d '{"operation":"subtract","left":"2","right":"7"}' \
      http://127.0.0.1:8000/api/v1/calculate

Ответ HTTP 200: {"result":"-5"}. Неверный запрос возвращает HTTP 422 и структурированное русскоязычное сообщение error (code, message, fields). Операнды — JSON-строки, не числа. Подробнее: [REST API](docs/requirements/features/calc/api-requirements.md), [контракт данных](docs/requirements/features/calc/data-requirements.md).

## Тестирование, трассируемость и CI

Перед тестами установить зависимости и собрать интерфейс (см. локальный запуск).

    uv run --locked python scripts/trace_check.py check
    uv run --locked pytest -q -m "not ui"
    uv run --locked playwright install chromium
    uv run --locked pytest -q -m ui

Для Linux-окружения, где библиотек браузера нет, Playwright предлагает playwright install --with-deps chromium (может требовать права установки системных пакетов). Если уже есть совместимый Chromium, можно указать CALCULATOR_CHROMIUM=/путь/к/chromium. Все тесты вместе: uv run --locked pytest -q.

В GitHub Actions автоматически выполняются проверки при pull request в main и push в main: установка по lock-файлам, React build, trace, unit/API/quality, Playwright, Zensical и отдельный Docker build + smoke. Результаты доступны в Actions и его артефактах. Локальный отчёт не заменяет результат CI конкретного commit.

Контроль изменения: uv run --locked python scripts/trace_check.py impact. Изменения оцениваются перед обновлением снимка; не обновляйте baseline только ради восстановления PASS.

## Документация Zensical

[Открыть документацию Calculator](https://dmitrykhilko.github.io/calculator/). После успешных проверок и Docker smoke в main GitHub Actions публикует содержимое site/ в GitHub Pages. Приложение запускается отдельно.

    uv run --locked zensical build --strict
    uv run --locked zensical serve --dev-addr 127.0.0.1:8001

Собранный статический сайт находится в site/, локальная документация — http://127.0.0.1:8001. Это независимый сайт документации; /docs приложения — OpenAPI.

| Документ | Для кого и зачем |
|---|---|
| [Начальная страница](docs/index.md) | Навигация по полному комплекту |
| [Документация заказчика](docs/customer/acceptance.md) | Область версии, проверка и приёмка |
| [Руководство пользователя](docs/user/user-guide.md) | Вычисления через браузер или API |
| [Продуктовый бриф](docs/requirements/business-context/product-brief.md) | Нужды, область, исходные условия |
| [Бизнес-требования](docs/requirements/business-context/business-requirements.md), [каталог F/SF](docs/requirements/business-context/feature-catalog.md) | Цели и правила |
| [Архитектура](docs/architecture/architecture.md), [ADR](docs/architecture/decisions.md) | Технические решения |
| [Системные требования](docs/requirements/features/calc/system-requirements.md), [AC](docs/quality/acceptance-index.md) | Контракты и первичные Gherkin-сценарии |
| [Стандарты v0.1](docs/standards/standards.md), [трассируемость](docs/standards/traceability.md) | Правила создания и изменения артефактов |
| [Поставка и эксплуатация](docs/operations/deployment.md) | Runbook, smoke, восстановление |
| [Отчёт проверки](docs/quality/verification-report.md) | Фактические результаты и ограничения |

## Структура репозитория

    docs/                         инженерные артефакты и документация
      requirements/               BA, глобальные требования, SA, Gherkin
      architecture/               архитектура и ADR
      standards/                  стандарты и шаблоны v0.1
      quality/                    AC и проверка
      customer/ user/ operations/ материалы для соответствующих ролей
    src/calculator/               Python backend и Decimal-домен
    frontend/                     React и Vite
    tests/                        unit, API, quality и UI
    scripts/trace_check.py        извлечение связей, SHA-256, контроль изменений
    artifacts/traceability/       реестр, базовый снимок хэшей
    artifacts/verification/       свидетельства фактических проверок
    .github/workflows/ci.yml      GitHub Actions
    Dockerfile                    сборка и запуск контейнера

## Ограничения версии и приёмка

Учебный продукт предназначен для локального использования и контролируемого тестирования. Для промышленного публичного размещения отдельно согласовать TLS, защиту от злоупотреблений, ограничения ресурсов и требования безопасности/нагрузки. Нормативное соответствие и SLA не заявлены.

Рабочие документы имеют статус Ready; решение Approved принимает владелец по конкретной версии Git. После изменения требований необходимо оценить влияние на AC, код, автотесты, документацию и контрольные суммы.
