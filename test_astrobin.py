from typing import Optional
import allure
import pytest
from conftest import attach_screenshot
from pydantic import BaseModel, Field
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://app.astrobin.com/"

class SearchModel(BaseModel):
    query: str = Field(min_length=1, description="Строка поискового запроса")
    expected_part: str = Field(description="Ожидаемая подстрока в URL")


class RouteModel(BaseModel):
    path: str = Field(min_length=1)
    expected_code: int = 200

@allure.epic("AstroBin Web Application")
@allure.feature("Главная страница и UI")
@pytest.mark.ui
class TestAstrobinUI:

    @allure.story("TC-UI-01: Доступность главной страницы")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.positive
    def test_main_page_loaded(self, driver):
        wait = WebDriverWait(driver, 15)

        with allure.step("Переход на главную страницу"):
            driver.get(BASE_URL)

        with allure.step("Проверка заголовка"):
            assert (
                "AstroBin" in driver.title
            ), f"Некорректный заголовок: {driver.title}"

        with allure.step("Проверка наличия поля поиска"):
            search_input = wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//input[@type='search' or @type='text']")
                )
            )
            assert search_input.is_displayed(), "Строка поиска не отображается"

        attach_screenshot(driver, "Главная страница AstroBin")


@allure.epic("AstroBin Web Application")
@allure.feature("Модуль поиска")
@pytest.mark.search
class TestAstrobinSearch:
    @allure.story(
        "TC-SRCH-01: Параметризованный поиск астрономических объектов"
    )
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.positive
    @pytest.mark.parametrize(
        "query, expected_url_param",
        [
            ("Andromeda", "search"),
            ("M42", "search"),
            ("Jupiter", "search"),
        ],
        ids=["Galaxies-Andromeda", "Nebulae-M42", "Planets-Jupiter"],
    )
    def test_search_valid_objects(self, driver, query: str, expected_url_param: str):
        search_data = SearchModel(query=query, expected_part=expected_url_param)

        wait = WebDriverWait(driver, 15)

        with allure.step(f"Открытие главной страницы для запроса: {search_data.query}"):
            driver.get(BASE_URL)

        with allure.step(f"Ввод валидированного запроса '{search_data.query}'"):
            search_input = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//input[@type='search' or @type='text']")
                )
            )
            search_input.clear()
            search_input.send_keys(search_data.query)
            search_input.send_keys(Keys.RETURN)

        with allure.step(
            f"Проверка перехода (URL должен содержать '{search_data.expected_part}')"
        ):
            wait.until(
                lambda d: search_data.expected_part in d.current_url.lower()
                or "q=" in d.current_url.lower()
            )
            assert (
                search_data.expected_part in driver.current_url.lower()
                or "q=" in driver.current_url.lower()
            )

        attach_screenshot(driver, f"Поиск_{search_data.query}")

    @allure.story("TC-SRCH-02: Негативная параметризация поиска несуществующих данных")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    @pytest.mark.parametrize(
        "invalid_query, test_case_type",
        [
            ("xyzqwerty999notfound", "Случайный набор букв"),
            ("@@@###$$$^^^", "Специальные символы"),
        ],
        ids=["NonExistentLetters", "SpecialSymbols"],
    )
    def test_search_negative_inputs(
        self, driver, invalid_query: str, test_case_type: str
    ):
        wait = WebDriverWait(driver, 15)

        with allure.step("Открытие главной страницы"):
            driver.get(BASE_URL)

        with allure.step(f"Отправка некорректного запроса ({test_case_type}): '{invalid_query}'"):
            search_input = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//input[@type='search' or @type='text']")
                )
            )
            search_input.clear()
            search_input.send_keys(invalid_query)
            search_input.send_keys(Keys.RETURN)

        with allure.step("Проверка отсутствия системной ошибки"):
            page_content = wait.until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            ).text
            assert (
                "Server Error" not in page_content
            ), "Приложение упало с Server Error"

        attach_screenshot(driver, f"Негативный_поиск_{test_case_type}")


@allure.epic("AstroBin Web Application")
@allure.feature("Навигация и ссылки")
@pytest.mark.navigation
class TestAstrobinNavigation:

    @allure.story("TC-NAV-01: Параметризованный переход по ключевым разделам")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.positive
    @pytest.mark.parametrize(
        "subpath, expected_keyword",
        [
            ("equipment/explorer", "equipment"),
            ("search", "search"),
        ],
        ids=["Equipment_Page", "Search_Page"],
    )
    def test_navigation_sections(
        self, driver, subpath: str, expected_keyword: str
    ):
        route = RouteModel(path=subpath)

        wait = WebDriverWait(driver, 15)
        target_url = f"{BASE_URL}{route.path}"

        with allure.step(f"Переход по проверенному маршруту: {target_url}"):
            driver.get(target_url)

        with allure.step(f"Проверка URL на наличие '{expected_keyword}'"):
            wait.until(lambda d: expected_keyword in d.current_url.lower())
            assert expected_keyword in driver.current_url.lower()

        attach_screenshot(driver, f"Раздел_{expected_keyword}")

    @allure.story("TC-NAV-02: Негативная проверка перехода по битому URL")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.negative
    def test_broken_route_handling(self, driver):
        wait = WebDriverWait(driver, 15)
        broken_url = "https://app.astrobin.com/non-existent-page-404-check"

        with allure.step(f"Переход по несуществующему URL: {broken_url}"):
            driver.get(broken_url)

        with allure.step("Проверка корректной обработки (SPA отобразил интерфейс)"):
            body = wait.until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            assert body.is_displayed(), "Тело страницы не отрисовалось"
            assert "500 Internal Server Error" not in driver.title

        attach_screenshot(driver, "Обработка 404")