from datetime import datetime, timezone
from pathlib import Path
import secrets

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://www.materik-m.ru"


def main() -> None:
    suffix = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    email = f"artem.tpo.{suffix}@example.test"
    password = f"Tpo-{secrets.token_urlsafe(10)}!"
    phone_suffix = suffix[-7:]
    phone = f"+7(999) {phone_suffix[:3]}-{phone_suffix[3:]}"

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.set_default_timeout(45_000)
        page.goto(BASE_URL, wait_until="domcontentloaded")
        page.locator("a.show-pvp-auth-block:visible").first.click()
        page.locator("#pvp-auth-register-btn:visible").click()
        form = page.locator("#form_register")
        form.locator('input[name="REGISTER[NAME]"]').fill("Артём")
        form.locator('input[name="REGISTER[LAST_NAME]"]').fill("Дрождев")
        form.locator('input[name="REGISTER[EMAIL]"]').fill(email)
        form.locator('input[name="REGISTER[PERSONAL_PHONE]"]').fill(phone)
        form.locator('input[name="REGISTER[PASSWORD]"]').fill(password)
        form.locator('input[name="REGISTER[CONFIRM_PASSWORD]"]').fill(password)
        with page.expect_navigation(wait_until="domcontentloaded"):
            with page.expect_response(
                lambda response: response.request.method == "POST"
                and response.url.rstrip("/") == BASE_URL.rstrip("/")
            ) as registration:
                form.locator("#register_btn").click()
        assert registration.value.ok
        assert page.locator("#reg_block .error").count() == 0
        browser.close()

    env_text = "\n".join(
        [
            f"BASE_URL={BASE_URL}",
            "BROWSER=chrome",
            "HEADLESS=true",
            "TIMEOUT_MS=45000",
            "LOG_LEVEL=INFO",
            f"E2E_EMAIL={email}",
            f"E2E_PASSWORD={password}",
            "BILLING_FIRST_NAME=Artem",
            "BILLING_LAST_NAME=Drozhdev",
            f"BILLING_EMAIL={email}",
            "BILLING_COUNTRY=Россия",
            "BILLING_REGION=Санкт-Петербург",
            "BILLING_CITY=Санкт-Петербург",
            "BILLING_ADDRESS=Невский проспект, 1",
            "BILLING_ZIP=191025",
            "BILLING_PHONE=+79990000000",
            "",
        ]
    )
    (ROOT / ".env").write_text(env_text, encoding="utf-8")
    print("Created an isolated test account.")
    print("Credentials were saved only to local .env (ignored by Git).")


if __name__ == "__main__":
    main()
