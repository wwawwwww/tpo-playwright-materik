from playwright.sync_api import Locator, Page, expect

from core.config import settings
from core.logging import get_logger

log = get_logger(__name__)


class BaseElement:
    def __init__(self, page: Page, selector: str):
        self.locator: Locator = page.locator(selector)

    def click(self) -> None:
        expect(self.locator).to_be_visible()
        expect(self.locator).to_be_enabled()
        self.locator.click()

    def fill(self, value: str) -> None:
        expect(self.locator).to_be_visible()
        self.locator.fill(value)


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page
        self.page.set_default_timeout(settings.timeout_ms)

    def open(self) -> None:
        url = f"{settings.base_url}{self.path}"
        log.info("Opening %s", url)
        self.page.goto(url, wait_until="domcontentloaded")

