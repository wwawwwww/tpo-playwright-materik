from decimal import Decimal

import allure
import pytest

from core.config import settings
from ui.login_page import LoginPage
from ui.shop_pages import CartPage, CheckoutPage, HomePage, ProductPage, SearchPage

PRODUCT = "Цемент М500 Д0 Цемрос (Евроцемент) ЦЕМ I 42,5Н 50кг"
PRICE = Decimal("628.80")
QUANTITY = 1


@allure.id("TK-O-01/O-06/O-07/O-12/O-17—O-22")
@allure.title("Покупка цемента: вход, поиск, корзина и создание заказа")
@pytest.mark.e2e
@pytest.mark.smoke
def test_order_creation(page):
    with allure.step("Авторизоваться"):
        login = LoginPage(page)
        login.open()
        login.login(settings.account_email, settings.account_password)
        login.expect_authenticated_as(settings.account_email)

    with allure.step("Очистить корзину предыдущих запусков"):
        CartPage(page).clear()

    with allure.step("Найти товар"):
        HomePage(page).search(PRODUCT)
        search = SearchPage(page)
        search.expect_product(PRODUCT)
        search.open_product(PRODUCT)

    with allure.step("Проверить карточку и добавить товар"):
        product = ProductPage(page)
        product.expect_product(PRODUCT, PRICE)
        product.add_to_cart(QUANTITY)

    with allure.step("Проверить корзину"):
        cart = CartPage(page)
        cart.open()
        cart.expect_line(PRODUCT, QUANTITY, PRICE)
        cart.checkout()

    with allure.step("Оформить и подтвердить заказ"):
        checkout = CheckoutPage(page)
        order_number, total = checkout.complete_checkout(settings.billing(), PRODUCT)
        checkout.expect_order_details(order_number, PRODUCT, QUANTITY, total)
        allure.attach(order_number, "order-number", allure.attachment_type.TEXT)

