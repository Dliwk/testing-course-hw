from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class HomePage:
    def __init__(self, browser, base_url):
        self.browser = browser
        browser.get(f"{base_url}/home")

    def open(self, title):
        self.browser.find_element(By.LINK_TEXT, title).click()


class DynamicIdPage:
    button = (By.XPATH, "//button[normalize-space()='Button with Dynamic ID']")

    def __init__(self, browser):
        self.browser = browser

    def click_button(self):
        button = WebDriverWait(self.browser, 5).until(EC.element_to_be_clickable(self.button))
        button.click()
        return button.get_attribute("id")


class TextInputPage:
    def __init__(self, browser):
        self.browser = browser

    def rename_button(self, text):
        self.browser.find_element(By.ID, "newButtonName").send_keys(text)
        button = self.browser.find_element(By.ID, "updatingButton")
        button.click()
        return button.text


class AjaxPage:
    def __init__(self, browser):
        self.browser = browser

    def load_label(self):
        self.browser.find_element(By.ID, "ajaxButton").click()
        label = WebDriverWait(self.browser, 25).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "#content p"))
        )
        label.click()
        return label.text
