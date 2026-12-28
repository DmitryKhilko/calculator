"""Десятичная арифметика без зависимости от транспорта."""

from decimal import Decimal, localcontext
import re
from typing import Literal

Operation = Literal["add", "subtract"]
OPERAND_PATTERN = r"^-?[0-9]{1,12}(?:\.[0-9]{1,6})?$"


# trace-unit: code:domain.parse_operand | implements: DR-001 BR-002 FR-CALC-002
def parse_operand(raw: str) -> Decimal:
    """Проверяет точную грамматику операнда и преобразует его в Decimal."""
    if not isinstance(raw, str) or re.fullmatch(OPERAND_PATTERN, raw) is None:
        raise ValueError("Введите число: до 12 целых и до 6 дробных цифр.")
    return Decimal(raw)


# trace-unit: code:domain.add | implements: FR-CALC-ADD-001 BR-001 ADR-002
def add(left: Decimal, right: Decimal) -> Decimal:
    """Точная сумма двух допустимых операндов."""
    with localcontext() as context:
        context.prec = 32
        return left + right


# trace-unit: code:domain.subtract | implements: FR-CALC-SUB-001 BR-001 BR-004 ADR-002
def subtract(left: Decimal, right: Decimal) -> Decimal:
    """Точная разность первого и второго операндов."""
    with localcontext() as context:
        context.prec = 32
        return left - right


# trace-unit: code:domain.format_result | implements: DR-002 BR-003
def format_result(value: Decimal) -> str:
    """Представляет точный результат без экспоненты и лишних нулей."""
    if value.is_zero():
        return "0"
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


# trace-unit: code:domain.calculate | implements: FR-CALC-ADD-001 FR-CALC-SUB-001 BR-005 DR-002
def calculate(operation: Operation, left: str, right: str) -> str:
    """Маршрутизирует одну операцию, не сохраняя состояние."""
    a, b = parse_operand(left), parse_operand(right)
    if operation == "add":
        return format_result(add(a, b))
    if operation == "subtract":
        return format_result(subtract(a, b))
    raise ValueError("Неподдерживаемая операция.")
