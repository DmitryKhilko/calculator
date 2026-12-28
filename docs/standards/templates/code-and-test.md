---
id: "01a2ba1e-995e-7981-a224-f6f016203969"
title: "Шаблоны реализации и автотестов"
version: "0.1"
status: "Ready"
---

# Шаблоны реализации и автотестов

Вход — согласуемые FR, DR, AR, UI и ADR; не выводить эталон из кода. Код:

    # trace-unit: code:module.function | implements: FR-EXAMPLE-001
    def function(value):
        # Реализация согласованного контракта
        ...

Тест:

    # trace-unit: test:module.test_function | verifies: FR-EXAMPLE-001 | acceptance: AC-EXAMPLE-001
    def test_function():
        # Вход и ожидаемый результат из первичного AC
        assert function(input_value) == expected

Для класса и каждого контрактно значимого метода использовать отдельные стабильные anchors; вспомогательные конструкции связывать с ADR/NFR. Имена тестов, pytest ids и Gherkin examples обеспечивают идентифицируемость. Playwright находит элементы по data-testid; проверяет наблюдаемое поведение, не внутреннюю реализацию. Сборка/тесты не означают Approved.
