from pathlib import Path

import allure
import pytest
from playwright.sync_api import expect, sync_playwright

from core.browser import launch_browser
from core.config import settings
from core.logging import get_logger, safe_log_tail

log = get_logger(__name__)
expect.set_options(timeout=settings.timeout_ms)


def pytest_sessionstart(session):
    results_dir = Path("allure-results")
    results_dir.mkdir(exist_ok=True)
    (results_dir / "environment.properties").write_text(
        "Target=Интернет-магазин Материк\n"
        f"Base URL={settings.base_url}\n"
        f"Browser={settings.browser}\n"
        f"Headless={settings.headless}\n",
        encoding="utf-8",
    )


@pytest.fixture
def page():
    with sync_playwright() as pw:
        browser = launch_browser(pw)
        context = browser.new_context(
            locale="ru-RU",
            viewport={"width": 1440, "height": 1000},
        )
        blocked_hosts = (
            "mc.yandex.ru",
            "yandex.ru",
            "yandex.net",
            "portal.tdmaterik.ru",
            "diginetica.net",
            "jivosite.com",
        )

        def optimize_for_vpn(route):
            request = route.request
            if request.resource_type in {"image", "media", "font"} or any(
                host in request.url for host in blocked_hosts
            ):
                route.abort()
            else:
                route.continue_()

        context.route("**/*", optimize_for_vpn)
        page = context.new_page()
        yield page
        context.close()
        browser.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and "page" in item.funcargs:
        page = item.funcargs["page"]
        try:
            masks = [
                page.locator(".header-btns__btn-text"),
                page.locator("#ajax-login-form input"),
                page.locator("#js-person-name"),
                page.locator("#js-person-phone"),
                page.locator("#js-delivery-address"),
                page.locator('input[type="email"]'),
                page.locator('input[id*="Email"]'),
                page.locator('input[id*="Phone"]'),
                page.locator('input[id*="Address"]'),
            ]
            screenshot = page.screenshot(full_page=True, mask=masks)
            allure.attach(
                screenshot,
                name="failure-screenshot" if report.failed else "final-state-screenshot",
                attachment_type=allure.attachment_type.PNG,
            )
        except Exception as error:
            reason = f"Screenshot is unavailable: {type(error).__name__}"
            log.warning(reason)
            allure.attach(reason, "screenshot-unavailable", allure.attachment_type.TEXT)
        if report.failed:
            allure.attach(safe_log_tail(), "safe-log-tail", allure.attachment_type.TEXT)

