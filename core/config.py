from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Environment variable {name} is required")
    return value


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv(
        "BASE_URL", "https://www.materik-m.ru"
    ).rstrip("/")
    browser: str = os.getenv("BROWSER", "chromium")
    headless: bool = os.getenv("HEADLESS", "true").lower() == "true"
    timeout_ms: int = int(os.getenv("TIMEOUT_MS", "15000"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()

    @property
    def account_email(self) -> str:
        return _required("E2E_EMAIL")

    @property
    def account_password(self) -> str:
        return _required("E2E_PASSWORD")

    def billing(self) -> "BillingData":
        return BillingData(
            first_name=_required("BILLING_FIRST_NAME"),
            last_name=_required("BILLING_LAST_NAME"),
            email=os.getenv("BILLING_EMAIL", self.account_email),
            country=os.getenv("BILLING_COUNTRY", "Россия"),
            region=os.getenv("BILLING_REGION", "Саратовская область"),
            city=_required("BILLING_CITY"),
            address=_required("BILLING_ADDRESS"),
            postal_code=_required("BILLING_ZIP"),
            phone=_required("BILLING_PHONE"),
        )


@dataclass(frozen=True)
class BillingData:
    first_name: str
    last_name: str
    email: str
    country: str
    region: str
    city: str
    address: str
    postal_code: str
    phone: str


settings = Settings()

