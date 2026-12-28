Feature: SF-CALC-SUB — вычитание двух чисел
  # Traces: SF-CALC-SUB FR-CALC-SUB-001 BR-001 BR-003 BR-004 DR-001 DR-002 AR-CALC-001 ADR-002
  @AC-CALC-SUB-001
  Scenario Outline: Точная разность допустимых операндов
    Given первый операнд "<left>" и второй операнд "<right>"
    When выполняется операция subtract через REST API
    Then HTTP статус равен 200
    And тело ответа содержит result со значением "<result>"

    Examples:
      | case   | left                 | right                 | result                |
      | SUB-01 | 7                    | 2                     | 5                     |
      | SUB-02 | 2                    | 7                     | -5                    |
      | SUB-03 | 5                    | -3                    | 8                     |
      | SUB-04 | 0.3                  | 0.1                   | 0.2                   |
      | SUB-05 | -999999999999.999999 | 999999999999.999999   | -1999999999999.999998 |
      | SUB-06 | 12.000001            | 12.000001             | 0                     |
      | SUB-07 | 0                    | 0.000001              | -0.000001             |
