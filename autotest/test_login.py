import allure
import pytest

from core.config import settings
from ui.login_page import LoginPage


AUTH_CASES = {
    "empty-email": ("", "ValidPass1!", "TK-A-03"),
    "empty-password": ("valid@example.test", "", "TK-A-04"),
    "invalid-email-format": ("broken-email", "ValidPass1!", "TK-A-05"),
    "unknown-account": ("missing@example.test", "ValidPass1!", "TK-A-06"),
    "wrong-password": (None, "WrongPass1!", "TK-A-07"),
}


@allure.id("TK-A-01")
@allure.title("Успешный вход по email и паролю")
@pytest.mark.auth
@pytest.mark.smoke
def test_login_success(page):
    login = LoginPage(page)
    login.open()
    login.login(settings.account_email, settings.account_password)
    login.expect_authenticated_as(settings.account_email)


@pytest.mark.auth
@pytest.mark.parametrize("case_name", AUTH_CASES, ids=AUTH_CASES)
def test_login_rejected(page, case_name):
    email, password, case_id = AUTH_CASES[case_name]
    allure.dynamic.id(case_id)
    allure.dynamic.title(f"Отказ во входе: {case_id}")
    login = LoginPage(page)
    login.open()
    login.login(settings.account_email if email is None else email, password)
    login.expect_rejected()

