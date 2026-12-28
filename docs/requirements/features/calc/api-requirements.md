---
id: "01a2ba16-3119-74f6-97e1-6f83c7fc3007"
title: "REST API"
version: "0.1"
status: "Ready"
---

# REST API

OpenAPI генерируется FastAPI из моделей request/response; нормативное описание здесь. Примеры запросов: см. руководство пользователя и первичные AC. Не публикуется отдельная копия OpenAPI для редактирования.

## AR-CALC-001 — Вычисление

**Тип и состояние:** AR; Ready (кандидат на утверждение).

**Требование / содержание:** POST /api/v1/calculate, Content-Type application/json. Тело DR-CALC-001. 200 и DR-CALC-002 при успехе; 422 и error при неверном запросе. Stateless; операция не имеет внешних побочных действий.

**Связи:** DR-CALC-001, DR-CALC-002, FR-CALC-002, FR-CALC-ADD-001, FR-CALC-SUB-001, BR-005

**Проверяемость:** AC-CALC-ADD-001, AC-CALC-SUB-001, AC-CALC-001, AC-CALC-002, AC-CALC-007.
