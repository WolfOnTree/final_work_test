from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pytest



@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    yield driver
    driver.quit()



def open_page_and_select_currency(driver, value):
    driver.get("http://localhost:8000/?balance=30000&reserved=20001")
    buttons = driver.find_elements(By.CSS_SELECTOR, '[role="button"]')
    buttons[value].click()

def find_clear_send_card_fild(driver, value):
    card_fild = driver.find_element(By.CSS_SELECTOR, '[placeholder="0000 0000 0000 0000"]')
    card_fild.clear()
    card_fild.send_keys(value)
    return card_fild

def find_clear_send_money_fild(driver, value):
    money_fild = driver.find_element(By.CSS_SELECTOR, '[placeholder="1000"]')
    money_fild.clear()
    money_fild.send_keys(value)
    return money_fild

#ОБЩЕЕ

def test_success_money_transfer(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, "1000")
    submit_button = driver.find_element(By.CSS_SELECTOR, ".g-button")
    submit_button.click()
    alert = WebDriverWait(driver, 10).until(EC.alert_is_present())
    assert alert.text == "Перевод 1000 ₽ на карту 0000000000000000 принят банком!"
    
def test_balance_after_success_money_transfer(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, "1000")
    submit_button = driver.find_element(By.CSS_SELECTOR, ".g-button")
    submit_button.click()
    alert = WebDriverWait(driver, 10).until(EC.alert_is_present())
    alert.accept()
    rub_sum = driver.find_element(By.ID, "rub-sum")

    actual = rub_sum.text
    expected = "29'000"
    assert actual == expected

def test_acceptable_value_for_other_currency(driver):
    open_page_and_select_currency(driver, 1)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, "1000")
    assert not driver.find_elements(By.CSS_SELECTOR, ".g-button")

def test_negative_value_on_balance(driver):
    driver.get("http://localhost:8000/?balance=-30000&reserved=20001")
    actual  = driver.find_element(By.ID, "rub-sum").text
    expected = "0"
    assert actual == expected

#ПОЛЕ КАРТЫ

def test_card_field_have_16_symbols(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    assert driver.find_elements(By.CSS_SELECTOR, '[placeholder="1000"]')

def test_card_field_have_15_symbols(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "000000000000000")
    assert not driver.find_elements(By.CSS_SELECTOR, '[placeholder="1000"]')

def test_card_field_have_17_symbols(driver):
    open_page_and_select_currency(driver, 0)
    card_fild = find_clear_send_card_fild(driver, "00000000000000000")
    actual = len(card_fild.get_attribute("value"))
    expected = 16
    assert actual == expected

def test_card_field_not_accept_letters(driver):
    open_page_and_select_currency(driver, 0)
    card_fild = find_clear_send_card_fild(driver, "!#$%^&*()")
    actual = card_fild.get_attribute("value")
    expected = ""
    assert actual == expected

def test_card_field_not_accept_special_characters(driver):
    open_page_and_select_currency(driver, 0)
    card_fild = find_clear_send_card_fild(driver, "abc")
    actual = card_fild.get_attribute("value")
    expected = ""
    assert actual == expected

#ДЕНЕЖНОЕ ПОЛЕ

def test_commission_is_correct(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "000000000000000")
    find_clear_send_money_fild(driver, 219)
    actual = driver.find_element(By.ID, "comission").text
    expected = "21"
    assert actual == expected

def test_card_money_equally_valid_value(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, 9099 )
    #9099 так как в значение комиссии есть ошибка программа округляет комиссию до сотен
    #и получается 9099 и комиссия 900 а допустимая 30000 - 20001 = 9999
    assert driver.find_elements(By.CSS_SELECTOR, ".g-button")

def test_card_money_biger_then_valid_value(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, 9100 )
    assert not driver.find_elements(By.CSS_SELECTOR, ".g-button")

def test_card_money_less_then_valid_value(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, 1)
    assert driver.find_elements(By.CSS_SELECTOR, ".g-button")

def test_card_money_value_is_0(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, 0)
    assert not driver.find_elements(By.CSS_SELECTOR, ".g-button")

def test_card_money_value_is_empty(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, "")
    assert not driver.find_elements(By.CSS_SELECTOR, ".g-button")

def test_card_money_value_is_negative_number(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    find_clear_send_money_fild(driver, -1)
    assert not driver.find_elements(By.CSS_SELECTOR, ".g-button")

def test_card_money_field_not_accept_letters(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    money_field = find_clear_send_money_fild(driver, "abc")
    actual = money_field.get_attribute("value")
    expected = ""
    assert actual == expected

def test_card_money_field_not_accept_special_characters(driver):
    open_page_and_select_currency(driver, 0)
    find_clear_send_card_fild(driver, "0000000000000000")
    money_field = find_clear_send_money_fild(driver, "!#$%^&*()")
    actual = money_field.get_attribute("value")
    expected = ""
    assert actual == expected