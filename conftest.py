import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def pytest_configure(config):
    """исключения PytestUnknownMarkWarning"""
    config.addinivalue_line("markers", "ui: тесты интерфейса")
    config.addinivalue_line("markers", "search: тесты поиска")
    config.addinivalue_line("markers", "navigation: тесты навигации")
    config.addinivalue_line("markers", "positive: позитивные тесты")
    config.addinivalue_line("markers", "negative: негативные тесты")


def attach_screenshot(driver, description="Скриншот"):
    allure.attach(
        driver.get_screenshot_as_png(),
        name=description,
        attachment_type=allure.attachment_type.PNG,
    )


@pytest.fixture(scope="function")
def driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(10)

    yield browser

    browser.quit()