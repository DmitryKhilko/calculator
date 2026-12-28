"""UI-сценарии Playwright связаны с AC и контрактами."""

from playwright.sync_api import expect
import pytest

from tests.spec_data import scenario_examples

pytestmark = pytest.mark.ui
VIEWPORTS = scenario_examples("acceptance.feature", "AC-CALC-006")


# trace-unit: code:tests.ui.fill | implements: UI-CALC-001
def fill(page, left, right):
    page.get_by_test_id("operand-left").fill(left)
    page.get_by_test_id("operand-right").fill(right)


# trace-unit: test:ui.test_calculation_and_clear | verifies: UI-CALC-001 FR-CALC-001 FR-CALC-003 FR-CALC-ADD-001 FR-CALC-SUB-001 NFR-003 CON-002 | acceptance: AC-CALC-003
def test_calculation_and_clear(page, live_url):
    page.goto(live_url)
    expect(page.get_by_role("heading", name="Калькулятор")).to_be_visible()
    expect(page.get_by_test_id("operation-add")).to_be_checked()
    expect(page.get_by_role("radio")).to_have_count(2)
    fill(page, " 0,1 ", "0,2")
    page.get_by_test_id("calculate").click()
    expect(page.get_by_test_id("result")).to_have_text("0.3")
    page.get_by_test_id("operand-right").fill("0,3")
    expect(page.get_by_test_id("result")).to_have_count(0)
    page.get_by_test_id("operation-subtract").check()
    page.get_by_test_id("calculate").click()
    expect(page.get_by_test_id("result")).to_have_text("-0.2")
    assert page.evaluate("localStorage.length === 0 && sessionStorage.length === 0")
    assert not page.context.cookies()
    page.reload()
    expect(page.get_by_test_id("operand-left")).to_have_value("")
    expect(page.get_by_test_id("result")).to_have_count(0)


# trace-unit: test:ui.test_invalid_then_retry | verifies: UI-CALC-001 FR-CALC-002 FR-CALC-003 FR-CALC-004 NFR-002 | acceptance: AC-CALC-004
def test_invalid_then_retry(page, live_url):
    page.goto(live_url)
    fill(page, "abc", "2")
    page.get_by_test_id("calculate").click()
    expect(page.get_by_test_id("error")).to_contain_text("Первое число")
    expect(page.get_by_role("alert")).to_be_visible()
    expect(page.get_by_test_id("result")).to_have_count(0)
    page.get_by_test_id("operand-left").fill("3")
    expect(page.get_by_test_id("error")).to_have_count(0)
    page.get_by_test_id("calculate").click()
    expect(page.get_by_test_id("result")).to_have_text("5")


# trace-unit: test:ui.test_network_then_retry | verifies: UI-CALC-001 FR-CALC-004 FR-CALC-005 NFR-002 | acceptance: AC-CALC-005
def test_network_then_retry(page, live_url):
    page.goto(live_url)
    fill(page, "2", "3")
    pattern = "**/api/v1/calculate"
    page.route(pattern, lambda route: route.abort())
    page.get_by_test_id("calculate").click()
    expect(page.get_by_test_id("error")).to_have_text("Не удалось выполнить расчёт. Попробуйте снова.")
    expect(page.get_by_test_id("result")).to_have_count(0)
    expect(page.get_by_test_id("calculate")).to_be_enabled()
    page.unroute(pattern)
    page.get_by_test_id("calculate").click()
    expect(page.get_by_test_id("result")).to_have_text("5")
    expect(page.get_by_test_id("error")).to_have_count(0)


# trace-unit: test:ui.test_responsive_keyboard | verifies: UI-CALC-001 FR-CALC-001 NFR-001 CON-002 | acceptance: AC-CALC-006
@pytest.mark.parametrize("example", VIEWPORTS, ids=[x["case"] for x in VIEWPORTS])
def test_responsive_keyboard(page, live_url, example):
    page.set_viewport_size({"width": int(example["width"]), "height": int(example["height"])})
    page.goto(live_url)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    left = page.get_by_label("Первое число", exact=True)
    right = page.get_by_label("Второе число", exact=True)
    expect(left).to_be_visible()
    expect(right).to_be_visible()
    page.keyboard.press("Tab")
    expect(left).to_be_focused()
    left.fill("1")
    right.fill("2")
    right.press("Enter")
    expect(page.locator('[aria-live="polite"]').get_by_test_id("result")).to_have_text("3")
    expect(page.get_by_test_id("calculate")).to_be_enabled()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


# trace-unit: test:ui.test_pending | verifies: UI-CALC-001 FR-CALC-003 FR-CALC-005 | acceptance: AC-CALC-008
def test_pending(page, live_url):
    page.goto(live_url)
    fill(page, "2", "3")
    held = []
    page.route("**/api/v1/calculate", lambda route: held.append(route))
    with page.expect_request("**/api/v1/calculate"):
        page.get_by_test_id("calculate").click()
    expect(page.get_by_test_id("calculate")).to_have_text("Вычисляем…")
    for name in ("operand-left", "operand-right", "operation-add", "operation-subtract", "calculate"):
        expect(page.get_by_test_id(name)).to_be_disabled()
    expect(page.get_by_test_id("result")).to_have_count(0)
    assert len(held) == 1
    held[0].continue_()
    expect(page.get_by_test_id("result")).to_have_text("5")
    expect(page.get_by_test_id("calculate")).to_be_enabled()
