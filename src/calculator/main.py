"""Транспорт FastAPI и статическое приложение React."""

from pathlib import Path
import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from calculator.contracts import (
    CalculationRequest,
    CalculationResponse,
    ErrorDetails,
    ErrorResponse,
    HealthResponse,
)
from calculator.domain import calculate

DEFAULT_UI = Path(__file__).resolve().parents[2] / "frontend" / "dist"


# trace-unit: code:main.validation_error | implements: FR-CALC-002 FR-CALC-004 DR-CALC-002 NFR-002 NFR-003 ADR-005
async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """Преобразует ошибки в ограниченный русскоязычный контракт."""
    fields: dict[str, str] = {}
    for error in exc.errors():
        loc = error.get("loc", ())
        field = loc[1] if len(loc) == 2 else None
        if field in {"left", "right"}:
            fields[field] = "Введите число: до 12 целых и до 6 дробных цифр."
        elif field == "operation":
            fields[field] = "Выберите сложение или вычитание."
        else:
            fields["request"] = "Проверьте структуру JSON-запроса."
    details = ErrorDetails(message="Проверьте введённые данные.", fields=fields)
    return JSONResponse(status_code=422, content=ErrorResponse(error=details).model_dump())


# trace-unit: code:main.body_error | implements: FR-CALC-002 FR-CALC-004 DR-CALC-002 ADR-005
async def body_error(request: Request, exc: HTTPException):
    """Ошибки декодирования до валидации модели FastAPI оборачивает в HTTP 400."""
    if request.scope.get("endpoint") is compute and isinstance(exc.__cause__, (ValueError, RecursionError)):
        return await validation_error(request, RequestValidationError([{"loc": ("body",)}]))
    return await http_exception_handler(request, exc)


# trace-unit: code:main.compute | implements: AR-CALC-001 FR-CALC-ADD-001 FR-CALC-SUB-001 FR-CALC-002 BR-005 NFR-003
def compute(request: CalculationRequest) -> CalculationResponse:
    """Обрабатывает один независимый REST-запрос."""
    return CalculationResponse(
        result=calculate(request.operation, request.left, request.right)
    )


# trace-unit: code:main.health | implements: AR-001 NFR-005
def health() -> HealthResponse:
    """Проверка доступности процесса."""
    return HealthResponse()


# trace-unit: code:main.create_app | implements: ADR-001 AR-CALC-001 AR-001 NFR-004 SR-001
def create_app(ui_dir: Path | None = None) -> FastAPI:
    """Создаёт API; статические файлы доступны после frontend build."""
    path = ui_dir or Path(os.environ.get("CALCULATOR_UI_DIR", DEFAULT_UI))
    application = FastAPI(
        title="Calculator API",
        description="Точный расчёт суммы и разности двух десятичных чисел.",
        version="0.1.0",
        debug=False,
    )
    application.add_exception_handler(400, body_error)
    application.add_exception_handler(RequestValidationError, validation_error)
    application.add_api_route(
        "/api/v1/calculate",
        compute,
        methods=["POST"],
        response_model=CalculationResponse,
        responses={422: {"model": ErrorResponse, "description": "Ошибка входных данных"}},
    )
    application.add_api_route(
        "/api/v1/health", health, methods=["GET"], response_model=HealthResponse
    )

    # trace-unit: code:main.index | implements: UI-CALC-001 ADR-001
    @application.get("/", include_in_schema=False)
    def index() -> FileResponse:
        """Отдаёт единственное представление Calculator."""
        file = path / "index.html"
        if not file.is_file():
            raise HTTPException(503, "Сначала соберите веб-интерфейс.")
        return FileResponse(file)

    if (path / "assets").is_dir():
        application.mount("/assets", StaticFiles(directory=path / "assets"), name="assets")
    return application


app = create_app()
