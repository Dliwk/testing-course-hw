import os

import pytest
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service

from pages import AjaxPage, DynamicIdPage, HomePage, TextInputPage


@pytest.fixture
def browser():
    options = Options()
    options.add_argument("-headless")
    if os.getenv("FIREFOX_BIN"):
        options.binary_location = os.environ["FIREFOX_BIN"]
    browser = webdriver.Firefox(
        options=options, service=Service(os.getenv("GECKODRIVER"))
    )
    try:
        yield browser
    finally:
        browser.quit()


@pytest.fixture
def home(browser):
    base_url = os.getenv("PLAYGROUND_URL", "http://localhost:3000").rstrip("/")
    return HomePage(browser, base_url)


def test_click_with_dynamic_id(browser, home):
    home.open("Dynamic ID")
    page = DynamicIdPage(browser)
    old_id = page.click_button()
    browser.refresh()
    new_id = page.click_button()
    assert old_id and new_id and old_id != new_id


def test_change_button_text(browser, home):
    home.open("Text Input")
    assert TextInputPage(browser).rename_button("Pizza ready") == "Pizza ready"


def test_wait_for_ajax_data(browser, home):
    home.open("AJAX Data")
    assert AjaxPage(browser).load_label() == "Data loaded with AJAX get request."
