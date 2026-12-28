"""Браузерные тесты на реально собранном веб-приложении."""

import os
from pathlib import Path
import socket
import threading
import time

import httpx2 as httpx
from playwright.sync_api import sync_playwright
import pytest
import uvicorn

from calculator.main import create_app

DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


# trace-unit: code:tests.ui.live_url | implements: ADR-001 NFR-004
@pytest.fixture(scope="session")
def live_url():
    if not (DIST / "index.html").is_file():
        pytest.fail("Не собран frontend: выполните npm --prefix frontend run build.")
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    server = uvicorn.Server(uvicorn.Config(create_app(DIST), log_level="warning"))
    thread = threading.Thread(target=lambda: server.run(sockets=[sock]), daemon=True)
    thread.start()
    try:
        for _ in range(100):
            try:
                if httpx.get(url + "/api/v1/health", timeout=0.5, trust_env=False).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.05)
        else:
            pytest.fail("Тестовый HTTP-сервер не готов.")
        yield url
    finally:
        server.should_exit = True
        thread.join(timeout=5)
        sock.close()


# trace-unit: code:tests.ui.browser | implements: NFR-001 CON-003 SR-001
@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        executable = os.getenv("CALCULATOR_CHROMIUM")
        instance = playwright.chromium.launch(executable_path=executable or None, headless=True)
        yield instance
        instance.close()


# trace-unit: code:tests.ui.page | implements: NFR-001 NFR-003 UI-CALC-001
@pytest.fixture
def page(browser):
    context = browser.new_context(locale="ru-RU", viewport={"width": 1280, "height": 800})
    page = context.new_page()
    yield page
    context.close()
