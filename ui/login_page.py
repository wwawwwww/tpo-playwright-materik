from playwright.sync_api import Page, expect

from core.config import settings
from core.logging import get_logger, mask
from ui.base import BaseElement, BasePage

log = get_logger(__name__)


class LoginPage(BasePage):

    path = "/"

    def __init__(self, page: Page):
        super().__init__(page)
        self.email = BaseElement(page, '#ajax-login-form input[name="USER_LOGIN"]')
        self.password = BaseElement(
            page, '#ajax-login-form input[name="USER_PASSWORD"]'
        )
        self.submit = page.locator('#ajax-login-form button[name="Login"]')

    def open(self) -> None:
        super().open()
        BaseElement(self.page, "a.show-pvp-auth-block:visible").click()
        expect(self.page.locator("#ajax-login-form:visible")).to_be_visible()

    def login(self, email: str, password: str) -> None:
        log.info("Submitting login for %s; password=<masked>", mask(email))
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()

    def expect_authenticated_as(self, email: str) -> None:
        expect(self.page.locator("a.show-pvp-auth-block:visible")).to_have_count(0)
        expect(self.page.locator('a[href*="logout=yes"]')).to_have_count(1)
        expect(self.page.locator(".header-btns__btn-text", has_text="Артём")).to_be_visible(
            timeout=settings.timeout_ms
        )
        log.info("Authenticated account verified for %s", mask(email))

    def expect_rejected(self) -> None:
        expect(self.page.locator("a.show-pvp-auth-block:visible").first).to_be_visible()
        expect(self.page.locator('a[href*="logout=yes"]')).to_have_count(0)
