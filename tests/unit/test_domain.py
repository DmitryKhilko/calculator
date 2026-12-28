"""Домен проверяется по независимым ожидаемым значениям Gherkin."""

from decimal import Decimal, localcontext

import pytest

from calculator.domain import calculate, parse_operand, format_result
from tests.spec_data import scenario_examples


ADD = scenario_examples("add.feature", "AC-CALC-ADD-001")
SUB = scenario_examples("subtract.feature", "AC-CALC-SUB-001")
INVALID = scenario_examples("acceptance.feature", "AC-CALC-001")


# trace-unit: test:domain.test_add | verifies: FR-CALC-ADD-001 BR-001 BR-003 DR-002 ADR-002 | acceptance: AC-CALC-ADD-001
@pytest.mark.parametrize("example", ADD, ids=[x["case"] for x in ADD])
def test_add(example):
    assert calculate("add", example["left"], example["right"]) == example["result"]


# trace-unit: test:domain.test_subtract | verifies: FR-CALC-SUB-001 BR-004 BR-001 DR-002 ADR-002 | acceptance: AC-CALC-SUB-001
@pytest.mark.parametrize("example", SUB, ids=[x["case"] for x in SUB])
def test_subtract(example):
    assert calculate("subtract", example["left"], example["right"]) == example["result"]


# trace-unit: test:domain.test_invalid_operand | verifies: FR-CALC-002 DR-001 BR-002 | acceptance: AC-CALC-001
@pytest.mark.parametrize("example", INVALID, ids=[x["case"] for x in INVALID])
def test_invalid_operand(example):
    with pytest.raises(ValueError):
        parse_operand(example["left"])


# trace-unit: test:domain.test_additional_invalid | verifies: DR-001 FR-CALC-002 | acceptance: AC-CALC-001
@pytest.mark.parametrize("invalid", [" 1", "1 ", "1\n", 1, None, "", "-"])
def test_additional_invalid(invalid):
    with pytest.raises(ValueError):
        parse_operand(invalid)


# trace-unit: test:domain.test_decimal_context | verifies: BR-001 BR-003 DR-002 ADR-002 | acceptance: AC-CALC-ADD-001
def test_decimal_context():
    with localcontext() as context:
        context.prec = 4
        assert calculate("add", "999999999999.999999", "0.000001") == "1000000000000"


# trace-unit: test:domain.test_format_result | verifies: BR-003 DR-002 | acceptance: AC-CALC-ADD-001
@pytest.mark.parametrize(("value", "expected"), [
    ("-0.000000", "0"), ("000123.4500", "123.45"), ("1000", "1000"), ("-2.000", "-2")
])
def test_format_result(value, expected):
    assert format_result(Decimal(value)) == expected
