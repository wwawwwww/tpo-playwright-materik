from decimal import Decimal
import json
import re
from urllib.parse import quote_plus

from playwright.sync_api import expect

from core.config import BillingData, settings
from core.logging import get_logger
from ui.base import BaseElement, BasePage

log = get_logger(__name__)


def money(text: str) -> Decimal:
    normalized = text.replace("\xa0", " ").replace(",", ".")
    match = re.search(r"\d+(?:[ .]\d{3})*(?:\.\d{1,2})?", normalized)
    if not match:
        raise AssertionError(f"Money value was not found in: {text!r}")
    return Decimal(match.group(0).replace(" ", ""))


class HomePage(BasePage):
    def search(self, query: str) -> None:
        BaseElement(self.page, "#title-search-input").fill(query)
        self.page.goto(
            f"{settings.base_url}/search/index.php?q={quote_plus(query)}&s=",
            wait_until="domcontentloaded",
        )


class SearchPage(BasePage):
    def _product_link(self, name: str):
        return self.page.locator("a.product-card-new__title", has_text=name).first

    def expect_product(self, name: str) -> None:
        expect(self._product_link(name)).to_be_visible()

    def open_product(self, name: str) -> None:
        self._product_link(name).click()


class ProductPage(BasePage):
    def expect_product(self, name: str, price: Decimal) -> None:
        expect(self.page.locator("h1.product__title:visible").first).to_have_text(name)
        actual_price = money(
            self.page.locator(".product__price-option--main").first.inner_text()
        )
        assert actual_price == price
        expect(self.page.locator('.product__order a[id$="_add_basket_link"]')).to_be_enabled()

    def add_to_cart(self, quantity: int) -> None:
        self.page.locator(".product-card-form__input").fill(str(quantity))
        add_button = self.page.locator('.product__order a[id$="_add_basket_link"]')
        with self.page.expect_response(
            lambda response: "action=ADD2BASKET" in response.url
        ) as cart_action:
            add_button.click()
        assert cart_action.value.ok, "The site rejected adding the product to cart"


class CartPage(BasePage):
    path = "/basket/"

    def clear(self) -> None:
        self.open()
        clear_form = self.page.locator('form[name="ClearBasket"]')
        if clear_form.count():
            log.info("Clearing the persisted account cart")
            with self.page.expect_navigation(wait_until="domcontentloaded"):
                clear_form.evaluate("form => form.submit()")
        expect(self.page.locator(".basket__item-row")).to_have_count(0)

    def expect_line(self, name: str, quantity: int, price: Decimal) -> None:
        row = self.page.locator(".basket__item-row", has_text=name)
        expect(row).to_be_visible()
        expect(row.locator('input[type="number"]')).to_have_value(str(quantity))
        unit = money(
            row.locator(".basket__price-value:not(.basket__price-value--old)")
            .first.inner_text()
        )
        subtotal = money(row.locator(".basket__item-summ").inner_text())
        total = money(self.page.locator(".basket__result-value").inner_text())
        assert unit == price
        assert subtotal == price * quantity
        assert total == subtotal

    def checkout(self) -> None:
        checkout = self.page.get_by_text(
            re.compile(r"^ОФОРМИТЬ$", re.IGNORECASE), exact=True
        ).last
        expect(checkout).to_be_visible()
        with self.page.expect_navigation(wait_until="domcontentloaded"):
            checkout.evaluate(
                "element => (element.closest('button, a') || element).click()"
            )
        expect(self.page).to_have_url(re.compile(r"/order/?(?:\?|$)"))


class CheckoutPage(BasePage):
    TEST_COMMENT = "ТЕСТОВЫЙ ЗАКАЗ ДЛЯ УЧЕБНОЙ РАБОТЫ — НЕ ОБРАБАТЫВАТЬ"

    def complete_checkout(
        self, data: BillingData, product_name: str
    ) -> tuple[str, Decimal]:
        expect(self.page.locator("h1", has_text="Оформление заказа")).to_be_visible()

        address = self.page.locator("#js-delivery-address")
        with self.page.expect_response(
            lambda response: "delivery_variants.php" in response.url
        ) as delivery_calculation:
            address.fill(f"{data.city}, {data.address}")
            address.press("Tab")
        assert delivery_calculation.value.ok, "Delivery calculation failed"

        name = self.page.locator("#js-person-name")
        if name.is_visible():
            name.fill(f"{data.first_name} {data.last_name}")
        phone = self.page.locator("#js-person-phone")
        if phone.is_visible():
            phone.fill(data.phone)

        cash_payment = self.page.locator(
            'input[name="PAY_SYSTEM_ID2"][value="2"]'
        )
        cash_payment.evaluate("element => element.click()")
        expect(cash_payment).to_be_checked()
        self.page.locator("#js-order-desc").fill(self.TEST_COMMENT)

        total_text = self.page.locator(".js-total-order-sum:visible").last.inner_text()
        total = money(total_text)

        submit = self.page.locator(".js-btn-order-save:visible").last
        expect(submit).to_be_enabled()
        with self.page.expect_navigation(wait_until="domcontentloaded"):
            submit.evaluate("button => button.form.requestSubmit(button)")

        response_text = self.page.locator("body").inner_text()
        payload = json.loads(response_text)
        order = payload.get("order", {})
        order_number = str(order.get("ID", ""))
        redirect_url = order.get("REDIRECT_URL", "")
        assert order_number and redirect_url, "Order ID or redirect URL is absent"
        self.page.goto(f"{settings.base_url}{redirect_url}", wait_until="domcontentloaded")
        return order_number, total

    def expect_order_details(
        self, order_number: str, product_name: str, quantity: int, total: Decimal
    ) -> None:
        body = self.page.locator("body")
        expect(body).to_contain_text(order_number)
        expect(body).to_contain_text(product_name)
        expect(body).to_contain_text(str(quantity))
        assert money(body.inner_text().split(product_name)[-1]) >= total
