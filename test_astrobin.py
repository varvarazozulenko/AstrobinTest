from typing import Optional
import allure
import pytest
from pydantic import BaseModel, Field
from conftest import attach_screenshot
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://app.astrobin.com/"

class SearchQueryData(BaseModel):
    query: str = Field(min_length=1)
    expected_url_part: str = Field()
    description: Optional[str] = "Поиск объекта"


class NavigationRouteData(BaseModel):
    path: str = Field()
    expected_title_part: str = Field(default="")
    is_positive: bool = Field(default=True)

SEARCH_TEST_CASES = [
    SearchQueryData(
        query="Andromeda",
        expected_url_part="search"
    ),
    SearchQueryData(
        query="M42",
        expected_url_part="search"
    ),
    SearchQueryData(
        query="Jupiter",
        expected_url_part="search"
    ),
]

@allure.epic("AstroBin Web Application")
@allure.feature("Главная страница и UI")
@pytest.mark.ui

class TestAstrobinUI:
    @allure.story("TC-UI-01")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.positive
    def test_main_page_loaded(self, driver):
        wait = WebDriverWait(driver, 15)

        with allure.step("Переход на главную страницу"):
            driver.get(BASE_URL)

        with allure.step("Проверка заголовка"):
            assert "AstroBin" in driver.title, f"Некорректный заголовок: {driver.title}"

        with allure.step("Проверка наличия поля поиска"):
            search_input = wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='search' or @type='text']"))
            )
            assert search_input.is_displayed(), "Строка поиска не отображается"

        attach_screenshot(driver, "Главная страница AstroBin")


@allure.epic("AstroBin Web Application")
@allure.feature("Модуль поиска")
@pytest.mark.search
class TestAstrobinSearch:

    @allure.story("TC-SRCH-01")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.positive
    def test_search_valid_object(self, driver):
        wait = WebDriverWait(driver, 15)
        query = "Andromeda"

        with allure.step("Открытие главной страницы"):
            driver.get(BASE_URL)

        with allure.step(f"Ввод поискового запроса '{query}'"):
            search_input = wait.until(
                EC.element_to_be_clickable((By.XPATH, "//input[@type='search' or @type='text']"))
            )
            search_input.clear()
            search_input.send_keys(query)
            search_input.send_keys(Keys.RETURN)

        with allure.step("Проверка перехода на страницу результатов поиска"):
            wait.until(lambda d: "search" in d.current_url.lower() or "q=" in d.current_url.lower())
            assert "search" in driver.current_url.lower() or "q=" in driver.current_url.lower()

        attach_screenshot(driver, f"Результаты поиска для {query}")

    @allure.story("TC-SRCH-02")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_search_non_existent_object(self, driver):
        wait = WebDriverWait(driver, 15)
        invalid_query = "xyzqwerty999notfoundobject"

        with allure.step("Открытие главной страницы"):
            driver.get(BASE_URL)

        with allure.step(f"Отправка некорректного запроса '{invalid_query}'"):
            search_input = wait.until(
                EC.element_to_be_clickable((By.XPATH, "//input[@type='search' or @type='text']"))
            )
            search_input.clear()
            search_input.send_keys(invalid_query)
            search_input.send_keys(Keys.RETURN)

        with allure.step("Проверка отсутствия системных сбоев при пустой выдаче"):
            page_content = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body"))).text
            assert "Server Error" not in page_content, "Приложение упало с Server Error"

        attach_screenshot(driver, "Поиск несуществующего объекта")


@allure.epic("AstroBin Web Application")
@allure.feature("Навигация и ссылки")
@pytest.mark.navigation
class TestAstrobinNavigation:

    @allure.story("TC-NAV-01")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.positive
    def test_navigate_to_equipment(self, driver):
        wait = WebDriverWait(driver, 15)

        with allure.step("Открытие главной страницы"):
            driver.get(BASE_URL)

        with allure.step("Прямой переход в раздел оборудования"):
            driver.get("https://app.astrobin.com/equipment/explorer")

        with allure.step("Проверка успешной загрузки каталога"):
            wait.until(lambda d: "equipment" in d.current_url)
            assert "equipment" in driver.current_url, "URL не содержит 'equipment'"

        attach_screenshot(driver, "Каталог оборудования")

    @allure.story("TC-NAV-02")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.negative
    def test_non_existent_page_handling(self, driver):
        wait = WebDriverWait(driver, 15)
        broken_url = "https://app.astrobin.com/non-existent-page-404-check"

        with allure.step(f"Переход по ложному URL: {broken_url}"):
            driver.get(broken_url)

        with allure.step("Проверка: страница 404 или редирект"):
            body = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            assert body.is_displayed(), "Тело страницы не отрисовалось"
            assert "500 Internal Server Error" not in driver.title

        attach_screenshot(driver, "Обработка 404")