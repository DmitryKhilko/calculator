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

## С чего начать

Команды рассчитаны на Bash в Ubuntu Server или Desktop. На VM запускайте их в терминале гостевой Ubuntu. Для первой установки нужны интернет и права sudo на установку системных пакетов. Git, uv и npm в каталоге проекта запускайте от обычного пользователя.

| Задача | Порядок действий |
|---|---|
| Только запустить приложение | [Получить код](#исходники) → [Docker](#docker) → [проверить API](#rest-api) |
| Открыть приложение с основного компьютера | [Доступ к VM](#доступ-к-vm) |
| Разрабатывать и тестировать | [Получить код](#исходники) → [установить инструменты](#среда-разработки) → [запустить тесты](#тестирование) |
| Открыть документацию | [Готовый сайт](https://dmitrykhilko.github.io/calculator/) или [локальная сборка](#документация-zensical) |

## Исходники

При первой установке выполните

```bash
sudo apt update
sudo apt install -y git curl ca-certificates
mkdir -p "$HOME/projects"
cd "$HOME/projects"
git clone https://github.com/DmitryKhilko/calculator.git
cd calculator
git rev-parse --short HEAD
```

Если репозиторий уже есть, достаточно перейти в него. Все дальнейшие команды выполняйте из корня проекта, где лежат `Dockerfile` и `pyproject.toml`.

```bash
cd "$HOME/projects/calculator"
git status -sb
```

Для обновления чистой рабочей копии на ветке `main` используйте `git pull --ff-only origin main`. При наличии своих изменений сначала сохраните их. После обновления повторите сборку выбранным способом.

## Docker

Для запуска достаточно работающего Docker с BuildKit. Python, uv, Node.js и npm устанавливаются внутри этапов сборки. База данных, файл `.env`, токены и отдельный сервер интерфейса не нужны.

### Установка в Ubuntu

Если `docker version` показывает Client и Server, переходите к сборке. Для новой установки выберите один вариант.

- **Snap**, как на проверенной Ubuntu VM. Если команда `snap` отсутствует, установите `sudo apt install -y snapd`. Затем выполните `sudo snap install docker` и проверьте `sudo snap services docker`.
- **Docker Engine** из [официального репозитория Docker для Ubuntu](https://docs.docker.com/engine/install/ubuntu/). После установки проверьте службу командой `sudo systemctl status docker`.

Для проверки доступа выполните `sudo docker version`. Если обычный `docker version` сообщает `permission denied` для `/var/run/docker.sock`, можно добавлять `sudo` перед командами Docker. Другой вариант для доверенного пользователя — членство в группе `docker`, которое фактически даёт права root.

```bash
getent group docker || sudo groupadd --system docker
sudo usermod -aG docker "$USER"
```

Для Snap после создания группы выполните следующие команды. Перезапуск службы может прервать работу других контейнеров, поэтому выберите подходящее время.

```bash
sudo snap disable docker
sudo snap enable docker
```

Выйдите из сеанса и войдите снова или выполните `newgrp docker`. Проверьте результат. Не открывайте сокет для записи всем пользователям.

```bash
id -nG
docker version
docker run --rm hello-world
```

### Сборка и первый запуск

```bash
docker build -t calculator:0.1.0 .
docker run -d --name calculator --restart unless-stopped \
  -p 127.0.0.1:8000:8000 calculator:0.1.0
docker ps
docker logs --tail 30 calculator
curl --retry 10 --retry-all-errors --retry-delay 1 -fsS http://127.0.0.1:8000/api/v1/health
```

Ожидается `{"status":"ok"}`. Через несколько секунд `docker ps` должен показать `healthy`. В браузере **на машине с Docker** откройте [калькулятор](http://127.0.0.1:8000/). Введите `0,1` и `0,2`, нажмите «Вычислить» и проверьте результат `0.3`. Затем проверьте `2 − 7 = -5`.

Если порт занят, смените только порт хоста на `-p 127.0.0.1:8080:8000` и используйте `8080` в адресах. Для разовой проверки вместо фонового запуска используйте `docker run --rm -p 127.0.0.1:8000:8000 calculator:0.1.0`. Остановка по Ctrl+C удалит этот временный контейнер.

За корпоративным прокси при ошибке `UnknownIssuer` используйте полный PEM-набор доверенных CA с сертификатом вашей организации. BuildKit передаст его только на время установки зависимостей. Для получения самих базовых образов доверие настраивается отдельно в Docker.

```bash
docker build --secret id=ca,src=/etc/ssl/certs/ca-certificates.crt -t calculator:0.1.0 .
```

### Управление и обновление

| Действие | Команда |
|---|---|
| Показать в том числе остановленные контейнеры | `docker ps -a` |
| Читать журнал до Ctrl+C | `docker logs -f calculator` |
| Остановить после работы | `docker stop calculator` |
| Снова запустить без сборки | `docker start calculator` |
| Перезапустить тот же контейнер | `docker restart calculator` |
| Удалить остановленный контейнер | `docker rm calculator` |
| Удалить ненужный образ, если он больше не используется | `docker image rm calculator:0.1.0` |

Политика `unless-stopped` запускает контейнер при старте Docker, если пользователь не остановил его вручную. Удалять Docker после проверки не требуется.

При обновлении сначала соберите новый образ. Существующий контейнер продолжит использовать старый образ даже после `docker restart`. Для замены с возможностью отката остановите его, переименуйте командой `docker rename calculator calculator-old` и повторите `docker run` с нужной привязкой порта. Проверьте health и обе операции. Для отката остановите и удалите новый контейнер, верните прежнему имя через `docker rename calculator-old calculator` и выполните `docker start calculator`.

## Доступ к VM

Адрес `127.0.0.1` относится к той машине, на которой открыт браузер. Если браузер находится на основном компьютере, выберите один способ доступа.

**Через SSH.** При доступном SSH-сервере на VM оставьте привязку Docker к `127.0.0.1`. На основном компьютере выполните команду, заменив имя пользователя и адрес на свои. Держите терминал открытым и перейдите на http://127.0.0.1:18000/. Если SSH уже проброшен на локальный порт 2222, используйте второй вариант.

```bash
ssh -N -L 127.0.0.1:18000:127.0.0.1:8000 user@192.168.1.100
```

```bash
ssh -p 2222 -N -L 127.0.0.1:18000:127.0.0.1:8000 user@127.0.0.1
```

**Через VirtualBox NAT.** Внутри VM выполните `ip -4 addr` и найдите адрес сетевого адаптера Ubuntu, например `10.0.2.15`. Адрес моста Docker `172.17.0.1` для этого не подходит. При создании контейнера замените параметр публикации порта на `-p 10.0.2.15:8000:8000`, подставив свой адрес. Для изменения привязки существующий контейнер нужно пересоздать. Если `docker ps` уже показывает `0.0.0.0:8000->8000/tcp`, пересоздание для проброса не требуется, но порт открыт на всех IPv4-интерфейсах VM.

В VirtualBox откройте **Настройки → Сеть → Адаптер NAT → Дополнительно → Проброс портов**. Пример правила

| Имя | Протокол | IP хоста | Порт хоста | IP гостя | Порт гостя |
|---|---|---|---|---|---|
| Calculator | TCP | 127.0.0.1 | 18000 | 10.0.2.15 | 8000 |

На основном компьютере откройте http://127.0.0.1:18000/. В режиме сетевого моста при доступности VM из доверенной сети используйте адрес гостя и порт 8000. Не выставляйте сервис в интернет.

## Среда разработки

### Установка uv, Python и Node.js

Проверьте `uv --version`, `node --version` и `npm --version`. Устанавливайте только недостающие инструменты. В CI используются uv 0.13.15 и Node.js 24. На Ubuntu VM также проверен uv 0.13.17. Для интерфейса проект требует Node.js от 22.12. Команды ниже предназначены для Ubuntu с Bash.

Установите [uv](https://docs.astral.sh/uv/getting-started/installation/) в учётную запись пользователя. Загруженные сценарии установки можно проверить перед запуском.

```bash
mkdir -p "$HOME/.local/bin"
curl -fsSL https://astral.sh/uv/0.13.15/install.sh -o "$HOME/uv-install.sh"
sh "$HOME/uv-install.sh"
export PATH="$HOME/.local/bin:$PATH"
uv --version
```

Если Node.js отсутствует, подключите репозиторий NodeSource для версии 24. Этот способ меняет системные источники APT и устанавливает npm вместе с Node.js.

```bash
curl -fsSL https://deb.nodesource.com/setup_24.x -o "$HOME/nodesource-24.sh"
sudo bash "$HOME/nodesource-24.sh"
sudo apt install -y nodejs
node --version
npm --version
```

### Подготовка проекта

```bash
cd "$HOME/projects/calculator"
uv python install 3.14.11
uv sync --locked
uv run --locked python --version
npm --prefix frontend ci
npm --prefix frontend run build
```

uv создаёт `.venv` по `uv.lock`. Активировать окружение вручную не нужно. Команда `npm ci` переустанавливает зависимости по `frontend/package-lock.json`. Vite собирает интерфейс в `frontend/dist`. Для модульных и API-тестов достаточно Python и `uv sync --locked`.

### Запуск без Docker

```bash
uv run --locked uvicorn calculator.main:app --host 127.0.0.1 --port 8000
```

Откройте http://127.0.0.1:8000/. Для остановки нажмите Ctrl+C. Если Docker уже использует этот порт, остановите контейнер или укажите `--port 8100`. После изменения React повторите сборку. Если при старте сервера каталог assets отсутствовал, перезапустите Uvicorn после сборки.

### Разработка с автоматическим обновлением

Освободите порт 8000. Из корня проекта откройте два терминала. В первом запустите API

```bash
uv run --locked uvicorn calculator.main:app --reload --host 127.0.0.1 --port 8000
```

Во втором запустите Vite

```bash
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Откройте http://127.0.0.1:5173/. Vite направляет запросы `/api` на `http://127.0.0.1:8000` согласно [vite.config.js](frontend/vite.config.js). Остановите оба процесса по Ctrl+C в каждом терминале.

### Необязательные настройки

| Параметр | Когда нужен |
|---|---|
| `CALCULATOR_UI_DIR` | Абсолютный путь к готовой сборке с `index.html` и `assets/`. По умолчанию используется `frontend/dist`, в контейнере — `/app/frontend/dist` |
| `CALCULATOR_CHROMIUM` | Путь к исполняемому файлу совместимого Chromium для UI-тестов. По умолчанию браузером управляет Playwright |
| `--host`, `--port` | Адрес и порт Uvicorn. В Codex Cloud при настроенном HTTP Preview 3000 используйте `--host 0.0.0.0 --port 3000` и ссылку среды |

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

Проверка ошибки ввода

```bash
curl -i -H 'Content-Type: application/json' \
  -d '{"operation":"add","left":"abc","right":"2"}' \
  http://127.0.0.1:8000/api/v1/calculate
```

Ожидается HTTP 422, `error.code` равен `validation_error`, а `error.fields.left` содержит русскую подсказку.

## Тестирование

Тесты запускаются из корня исходного проекта на машине разработчика. Выполните [подготовку проекта](#подготовка-проекта) один раз и повторяйте после обновления зависимостей. В рабочий Docker-образ средства тестирования не входят. Запущенный контейнер останавливать не нужно.

### Быстрая проверка без браузера

```bash
uv run --locked pytest -q -m "not ui"
```

Для версии 0.1.0 ожидается `96 passed, 6 deselected`. По отдельности группы можно запустить так

| Что проверяется | Команда |
|---|---|
| Арифметика Decimal, границы и форматирование | `uv run --locked pytest -v tests/unit` |
| Запросы, ответы, валидация, OpenAPI и health | `uv run --locked pytest -v tests/api` |
| Извлечение ID и анализ влияния изменений | `uv run --locked pytest -v tests/quality` |

### UI-тесты Playwright

При первой установке и после обновления Playwright загрузите Chromium и системные библиотеки. Запускайте от обычного пользователя. Установка системных пакетов может запросить пароль sudo.

```bash
uv run --locked playwright install --with-deps chromium
```

Если библиотеки уже есть, достаточно `uv run --locked playwright install chromium`. Перед запуском UI-тестов после изменения интерфейса обновите сборку

```bash
npm --prefix frontend run build
uv run --locked pytest -v -m ui
```

Ожидается `6 passed, 96 deselected`. Отбор по метке `-m` исключает остальные тесты из этого запуска. Playwright работает без графического рабочего стола. Тесты поднимают свой сервер на свободном порту и используют собранный интерфейс. Запускать Vite или Uvicorn отдельно не требуется.

Проверяются вычисление и очистка результата, исправление ввода, повтор после сетевой ошибки, клавиатура при 320×720 и 1280×800, блокировка формы во время ожидания. Пример запуска только мобильного варианта

```bash
uv run --locked pytest -v 'tests/ui/test_calculator.py::test_responsive_keyboard[UI-NARROW]'
```

Если загрузка Chromium заблокирована и уже установлен совместимый системный Chromium, проверьте путь командой `command -v chromium`. Укажите фактический путь, например

```bash
export CALCULATOR_CHROMIUM=/usr/bin/chromium
uv run --locked pytest -v -m ui
```

Настройка действует в текущем терминале, включая полный прогон. Для возврата к штатному браузеру выполните `unset CALCULATOR_CHROMIUM`.

### Полный прогон и отчёт

```bash
uv run --locked pytest -q
```

В версии 0.1.0 ожидается **102 passed** без ошибок и пропусков. Число тестов может измениться в следующих версиях. Для подробного вывода и отчёта JUnit XML выполните

```bash
mkdir -p test-results
uv run --locked pytest -v --junitxml=test-results/results.xml
```

Для диагностики первого сбоя используйте `uv run --locked pytest -x -vv`. После исправления повторите полный прогон. Проверка работающего Docker-контейнера через curl выполняется отдельно от pytest.

## Трассируемость и CI

Проверка текущего дерева относительно [снимка кандидата](artifacts/traceability/baseline.json) выполняется отдельно от тестов механизма трассировки

```bash
uv run --locked python scripts/trace_check.py check
```

Для текущей версии ожидается PASS и 171 объект. При несовпадении выполните `uv run --locked python scripts/trace_check.py impact`. Изучите CHANGED и REVIEW, проверьте связанные требования, первичные Gherkin, реализацию, тесты и документацию. Только после оценки и успешной регрессии автор намеренного изменения может выполнить `uv run --locked python scripts/trace_check.py record-candidate`, повторить `check` и проверить `git diff`. Для обычного запуска и приёмки обновлять снимок не требуется.

[Calculator CI](.github/workflows/ci.yml) запускается при PR в main, отправке в main и вручную. В [GitHub Actions](https://github.com/DmitryKhilko/calculator/actions) откройте запуск нужного коммита. Задание `verification` проверяет зависимости, React, связи, тесты и документацию. В Artifacts доступны `test-results` и `zensical-site`. Затем `container` проверяет образ, пользователя, отсутствие Node и тестовых пакетов, статус healthy, статику, обе операции и ошибку 422. Для main после успешных проверок `pages` публикует сайт. В настройках GitHub Pages источником должен быть GitHub Actions.

## Диагностика

| Симптом | Что проверить |
|---|---|
| `docker: command not found` или отказ доступа к сокету | См. [установку Docker](#установка-в-ubuntu). Если не работает и `sudo docker version`, проверьте службу |
| Имя calculator занято | `docker ps -a`. Для существующей установки используйте `docker start calculator` |
| Порт занят | `sudo ss -ltnp`. Выберите другой порт хоста или остановите свой предыдущий экземпляр |
| В VM сайт открывается, на хосте нет | Проверьте адрес привязки в `docker ps`, настройки NAT и [доступ к VM](#доступ-к-vm) |
| `uv`, `node` или `npm` не найдены | Проверьте PATH и [установку инструментов](#среда-разработки), откройте новый терминал |
| Ошибка 503 на главной или нет frontend/dist | Выполните `npm --prefix frontend ci` и `npm --prefix frontend run build`, затем перезапустите сервер |
| UI-тесты не находят браузер | Установите Chromium для того же пользователя, который запускает pytest, проверьте `CALCULATOR_CHROMIUM` |
| Контейнер unhealthy | Выполните `docker logs --tail 100 calculator`, проверьте health и порт. Для просмотра истории проверок используйте `docker inspect --format '{{json .State.Health}}' calculator` |

## Документация Zensical

[Открыть документацию Calculator](https://dmitrykhilko.github.io/calculator/). После успешных проверок и Docker smoke в main GitHub Actions публикует содержимое site/ в GitHub Pages. Приложение запускается отдельно.

После установки uv и выполнения `uv sync --locked` соберите сайт и запустите сервер документации. Для остановки нажмите Ctrl+C.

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
