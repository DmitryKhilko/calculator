Feature: F-CALC — общий контракт и использование калькулятора
  # Traces: FR-CALC-002 FR-CALC-004 DR-001 DR-CALC-001 DR-CALC-002 AR-CALC-001 BR-002 NFR-002
  @AC-CALC-001
  Scenario Outline: Недопустимый операнд
    Given операция add и второй операнд "2"
    When первый операнд равен "<left>"
    Then API возвращает 422 с кодом validation_error и ошибкой поля left
    And результат не возвращается

    Examples:
      | case   | left          |
      | INV-01 |               |
      | INV-02 | abc           |
      | INV-03 | 1e3           |
      | INV-04 | NaN           |
      | INV-05 | Infinity      |
      | INV-06 | 1234567890123 |
      | INV-07 | 0.1234567     |
      | INV-08 | +2            |
      | INV-09 | 1,2           |
      | INV-10 | .5            |
      | INV-11 | 2.            |
      | INV-12 | ١٢            |
      | INV-13 | --2           |

  # Traces: FR-CALC-002 FR-CALC-004 DR-CALC-001 DR-CALC-002 AR-CALC-001 CON-001 NFR-002
  @AC-CALC-002
  Scenario Outline: Недопустимый JSON-запрос
    When клиент отправляет JSON-тело "<body>"
    Then API возвращает 422 и code validation_error с полем "<field>"
    And ответ не содержит вычисленного результата или введённого значения

    Examples:
      | case   | body                                              | field     |
      | REQ-01 | {"operation":"multiply","left":"1","right":"2"}   | operation |
      | REQ-02 | {"operation":"add","left":1,"right":"2"}          | left      |
      | REQ-03 | {"operation":"add","left":"1"}                    | right     |
      | REQ-04 | {"operation":"add","left":"1","right":"2","x":3}  | request   |
      | REQ-05 | {                                                 | request   |
      | REQ-06 | {"operation":"subtract","left":"1","right":null}  | right     |
      | REQ-07 | []                                                | request   |

  # Traces: UI-CALC-001 FR-CALC-001 FR-CALC-003 FR-CALC-ADD-001 FR-CALC-SUB-001 CON-002 BR-003 NFR-003
  @AC-CALC-003
  Scenario: Вычисление и изменение операндов в браузере
    Given открыт русский интерфейс и по умолчанию выбрано сложение
    When пользователь вводит " 0,1 " и "0,2" и нажимает "Вычислить"
    Then отображается результат "0.3"
    When пользователь меняет второе число на "0,3"
    Then предыдущий результат исчезает
    When пользователь выбирает вычитание и нажимает "Вычислить"
    Then отображается результат "-0.2"
    And история не сохраняется в браузерном хранилище

  # Traces: UI-CALC-001 FR-CALC-002 FR-CALC-003 FR-CALC-004 NFR-002
  @AC-CALC-004
  Scenario: Исправление неверного числа
    Given пользователь ввёл "abc" и "2"
    When выполняет сложение
    Then результат отсутствует и отображается русская ошибка первого числа
    When пользователь исправляет первое число на "3"
    Then ошибка исчезает
    When повторяет расчёт
    Then отображается "5"

  # Traces: UI-CALC-001 FR-CALC-004 FR-CALC-005 NFR-002
  @AC-CALC-005
  Scenario: Временная ошибка связи
    Given пользователь ввёл "2" и "3" и соединение временно недоступно
    When выполняет сложение
    Then отображается понятное сообщение об ошибке и нет результата
    And форма доступна для повторного запроса
    When соединение восстановлено и пользователь повторяет расчёт
    Then отображается "5"

  # Traces: UI-CALC-001 FR-CALC-001 NFR-001 CON-002
  @AC-CALC-006
  Scenario Outline: Адаптивность и клавиатура
    Given браузер с шириной "<width>" и высотой "<height>" CSS px
    Then экран не имеет горизонтальной прокрутки и поля доступны по подписи
    When пользователь выбирает сложение, вводит "1" и "2" и нажимает Enter во втором поле
    Then aria-live область результата содержит "3"
    And кнопка и поля доступны с клавиатуры

    Examples:
      | case       | width | height |
      | UI-NARROW  | 320   | 720    |
      | UI-WIDE    | 1280  | 800    |

  # Traces: AR-001 AR-CALC-001 NFR-005 NFR-003 BR-005 CON-004
  @AC-CALC-007
  Scenario: Независимые запросы и доступность
    Given запущен сервер
    When клиент запрашивает GET /api/v1/health
    Then ответ 200 и status ok
    When клиент запрашивает add "7" и "2", затем subtract "1" и "5"
    Then ответы равны "9" и "-4" соответственно, без клиентской сессии

  # Traces: UI-CALC-001 FR-CALC-003 FR-CALC-005 NFR-002
  @AC-CALC-008
  Scenario: Защита от повторной отправки во время ожидания
    Given заполненные операнды "2" и "3" и задержанный ответ сервера
    When пользователь отправляет форму
    Then кнопка показывает "Вычисляем…" и поля, операция, кнопка недоступны
    And результат отсутствует
    When сервер отвечает успешно
    Then результат "5" и форма снова доступна
