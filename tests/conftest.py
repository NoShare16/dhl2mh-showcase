import pytest

from dhl2mh.config import Settings
from tests.paths import FIXTURES


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Skip, don't fail, tests whose real-order fixture is not present.

    Some tests run against real (anonymised-by-omission) Plenty/Shopware order
    exports. Those contain customer data and are kept out of the repository, so
    on a fresh clone the affected tests are reported as skipped.
    """
    outcome = yield
    report = outcome.get_result()
    exc = call.excinfo
    if (
        exc is not None
        and exc.errisinstance(FileNotFoundError)
        and str(FIXTURES) in str(getattr(exc.value, "filename", ""))
    ):
        report.outcome = "skipped"
        report.longrepr = (
            str(item.path), item.location[1] or 0,
            "Skipped: private order fixture not in repository",
        )


@pytest.fixture
def settings(monkeypatch, tmp_path) -> Settings:
    """Settings populated from env vars, ignoring any .env file."""
    env = {
        "APP_ENV": "dev",
        "REPORT_RECIPIENT_EMAIL": "ops@example.com",
        "PLENTY__USERNAME": "plenty-user",
        "PLENTY__PASSWORD": "plenty-pw",
        "PLENTY__BASE_URL": "https://plenty.test",
        "SHOPWARE__CLIENT_ID": "cid",
        "SHOPWARE__CLIENT_SECRET": "csec",
        "SHOPWARE__BASE_URL": "https://shopware.test",
        "DHL__UAT_USERNAME": "ACME",
        "DHL__UAT_PASSWORD": "uatpw",
        "DHL__PROD_USERNAME": "ACME",
        "DHL__PROD_PASSWORD": "prodpw",
        "DHL__UAT_BASE_URL": "https://dhl-uat.test/api",
        "DHL__PROD_BASE_URL": "https://dhl-prod.test/api",
        # Keep archived acknowledgements out of the working directory.
        "DHL__ACK_ARCHIVE_DIR": str(tmp_path / "acks"),
        "SMTP__HOST": "smtp.test",
        "SMTP__PORT": "587",
        "SMTP__USERNAME": "smtp-user",
        "SMTP__PASSWORD": "smtp-pw",
        "SMTP__FROM_EMAIL": "from@test.com",
    }
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    return Settings(_env_file=None)  # type: ignore[call-arg]


@pytest.fixture
def akeneo_settings(settings, monkeypatch) -> Settings:
    """Settings with both PIM instances configured (PIM-A first, then PIM-B)."""
    env = {
        "AKENEO__USERNAME": "pim-user",
        "AKENEO__PASSWORD": "pim-pw",
        "AKENEO_A__BASE_URL": "https://pim-a.test",
        "AKENEO_A__CLIENT_ID": "mk-cid",
        "AKENEO_A__SECRET": "mk-secret",
        "AKENEO_B__BASE_URL": "https://pim-b.test",
        "AKENEO_B__CLIENT_ID": "ml-cid",
        "AKENEO_B__SECRET": "ml-secret",
    }
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    return Settings(_env_file=None)  # type: ignore[call-arg]
