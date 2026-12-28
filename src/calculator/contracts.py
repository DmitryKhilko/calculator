"""Типизированные транспортные модели REST API."""

from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator

from calculator.domain import OPERAND_PATTERN, parse_operand

Operand = Annotated[str, StringConstraints(strict=True, pattern=OPERAND_PATTERN)]


# trace-unit: code:contracts.CalculationRequest | implements: DR-CALC-001 DR-001 FR-CALC-002
class CalculationRequest(BaseModel):
    """Ровно три обязательных поля; никакого автоматического coercion."""

    model_config = ConfigDict(extra="forbid", strict=True)
    operation: Literal["add", "subtract"]
    left: Operand
    right: Operand

    # trace-unit: code:contracts.CalculationRequest.validate_operand | implements: DR-001 FR-CALC-002
    @field_validator("left", "right")
    @classmethod
    def validate_operand(cls, value: str) -> str:
        """Проверяет полное совпадение, включая запрет переводов строк."""
        parse_operand(value)
        return value


# trace-unit: code:contracts.CalculationResponse | implements: DR-CALC-002 DR-002
class CalculationResponse(BaseModel):
    """Точное значение передаётся строкой."""

    result: str


# trace-unit: code:contracts.ErrorDetails | implements: DR-CALC-002 FR-CALC-004
class ErrorDetails(BaseModel):
    """Без исходных значений запроса."""

    code: Literal["validation_error"] = "validation_error"
    message: str
    fields: dict[str, str]


# trace-unit: code:contracts.ErrorResponse | implements: DR-CALC-002 FR-CALC-004
class ErrorResponse(BaseModel):
    error: ErrorDetails


# trace-unit: code:contracts.HealthResponse | implements: AR-001 NFR-005
class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
