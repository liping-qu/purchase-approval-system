"""UI 自动化全局 fixture：管理浏览器上下文，失败自动截屏并保存 Trace。"""
import os
from pathlib import Path

import allure
import pytest

ARTIFACTS_DIR = Path(__file__).resolve().parent / "reports" / "artifacts"


@pytest.fixture(scope="session")
def ui_base_url() -> str:
    return os.getenv("UI_BASE_URL", "http://localhost:8081").rstrip("/")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture
def tracked_page(browser, request, ui_base_url):
    """每个用例独立 BrowserContext（隔离 localStorage/Token），失败自动留存截图与 Trace。"""
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    context = browser.new_context(viewport={"width": 1440, "height": 900}, base_url=ui_base_url)
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    page = context.new_page()
    page.set_default_timeout(15000)

    yield page

    failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed
    safe_name = request.node.name.replace("/", "_").replace("[", "_").replace("]", "_")
    if failed:
        png_path = ARTIFACTS_DIR / f"{safe_name}.png"
        trace_path = ARTIFACTS_DIR / f"{safe_name}-trace.zip"
        png_bytes = page.screenshot(path=str(png_path), full_page=True)
        context.tracing.stop(path=str(trace_path))
        allure.attach(png_bytes, name=f"失败截图-{safe_name}", attachment_type=allure.attachment_type.PNG)
    else:
        context.tracing.stop()
    context.close()
