Feature: SF-CALC-ADD — сложение двух чисел
  # Traces: SF-CALC-ADD FR-CALC-ADD-001 BR-001 BR-003 DR-001 DR-002 AR-CALC-001 ADR-002
  @AC-CALC-ADD-001
  Scenario Outline: Точная сумма допустимых операндов
    Given первый операнд "<left>" и второй операнд "<right>"
    When выполняется операция add через REST API
    Then HTTP статус равен 200
    And тело ответа содержит result со значением "<result>"

    Examples:
      | case   | left                 | right                | result               |
      | ADD-01 | 2                    | 3                    | 5                    |
      | ADD-02 | -7                   | 2                    | -5                   |
      | ADD-03 | 0.1                  | 0.2                  | 0.3                  |
      | ADD-04 | -0.000001            | 0.000001             | 0                    |
      | ADD-05 | 999999999999.999999  | 999999999999.999999  | 1999999999999.999998 |
      | ADD-06 | 000.100000           | 0.200000             | 0.3                  |
      | ADD-07 | -0                   | 0                    | 0                    |
