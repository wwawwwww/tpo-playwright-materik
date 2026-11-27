from playwright.sync_api import Browser, Playwright

from core.config import settings
from core.logging import get_logger

log = get_logger(__name__)


def launch_browser(playwright: Playwright) -> Browser:
    if settings.browser in {"chrome", "msedge"}:
        log.info("Launching installed browser channel: %s", settings.browser)
        return playwright.chromium.launch(
            channel=settings.browser, headless=settings.headless
        )
    browser_type = getattr(playwright, settings.browser)
    log.info("Launching Playwright browser: %s", settings.browser)
    return browser_type.launch(headless=settings.headless)
