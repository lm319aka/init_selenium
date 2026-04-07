import time
import re
from typing import Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import *

from init_selenium.efs_collections.efs_collection_std import EFSCollection
from init_selenium.templates import EndpointFunctionStruct
from init_selenium.const import NO_REGEX

class EFSGmailCollection(EFSCollection):
    
    def __init__(self, driver, wait, mail, password, phone, **kwargs):
        super().__init__(driver, wait, mail, password, phone, **kwargs)

        self.efs_type_email = EndpointFunctionStruct(regex=NO_REGEX, func=self.type_email)
        self.efs_type_password = EndpointFunctionStruct(regex=NO_REGEX, func=self.type_password)
        self.efs_type_phone = EndpointFunctionStruct(regex=NO_REGEX, func=self.type_phone)
        self.efs_check_2steps = EndpointFunctionStruct(regex=NO_REGEX, func=self.check_if_2steps_verif_suggested)
        self.efs_recovery = EndpointFunctionStruct(regex=NO_REGEX, func=self.check_if_recovery_options_suggested)
        self.efs_home_addr = EndpointFunctionStruct(regex=NO_REGEX, func=self.check_if_home_address_suggested)
        self.efs_too_many = EndpointFunctionStruct(regex=NO_REGEX, func=self.check_if_too_many_attempts)
        self.efs_verif_code = EndpointFunctionStruct(regex=NO_REGEX, func=self.check_if_verification_code)
        self.efs_captcha = EndpointFunctionStruct(regex=NO_REGEX, func=self.check_if_capcha)
        self.efs_not_saving = EndpointFunctionStruct(regex=NO_REGEX, func=self.not_saving_info)
        self.efs_not_following = EndpointFunctionStruct(regex=NO_REGEX, func=self.not_following_suggestions)

    def type_email(self, driver, wait):
        try:
            mail_box = driver.find_element(By.CSS_SELECTOR, 'input[name="identifier"]')
            mail_box.send_keys(self.mail + Keys.RETURN)
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass

    def type_password(self, driver, wait):
        try:
            pwd_box = wait.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="Passwd"]')))
            pwd_box.send_keys(self.password + Keys.RETURN)
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass

    def type_phone(self, driver, wait):
        try:
            tp_box = wait.until(ec.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="tel"]')))
            tp_box.send_keys(self.phone + Keys.RETURN)
        except (NoSuchElementException, TimeoutException):
            pass

    def check_if_2steps_verif_suggested(self, driver, wait):
        try:
            # Check for 2-step verification text
            wait.until(ec.presence_of_element_located((By.XPATH, '//span[contains(text(), "Verificación en dos pasos")]')))
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass

    def check_if_recovery_options_suggested(self, driver, wait):
        if "recoveryoptions" in driver.current_url.lower():
            try:
                cancel_button = wait.until(ec.element_to_be_clickable((By.XPATH, '//div[.="Cancelar"]')))
                cancel_button.click()
            except (NoSuchElementException, TimeoutException):
                pass

    def check_if_home_address_suggested(self, driver, wait):
        if "homeaddress" in driver.current_url.lower():
            try:
                skip_button = wait.until(ec.element_to_be_clickable((By.XPATH, '//button[@aria-label="Saltar"]')))
                skip_button.click()
            except (NoSuchElementException, TimeoutException):
                pass

    def check_if_too_many_attempts(self, driver, wait):
        try:
            driver.find_element(By.XPATH, '//span[contains(text(), "Too many attempts")]')
            driver.quit()
            raise Exception("Too many attempts detected")
        except (NoSuchElementException, TimeoutException):
            pass

    def check_if_verification_code(self, driver, wait):
        try:
            code_box = wait.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input#idvPin')))
            code = input("Enter Google confirmation code: ")
            code_box.send_keys(code + Keys.RETURN)
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass

    def check_if_capcha(self, driver, wait):
        # We handle captcha by waiting manually or using an external solver
        if "google.com/sorry/" in driver.current_url or "accounts.google.com/v" in driver.current_url:
            print("CAPTCHA detected, please solve it manually.")
            while "google.com/sorry/" in driver.current_url:
                time.sleep(1)

    def not_saving_info(self, driver, wait):
        try:
            driver.find_element(By.XPATH, '//button[.="Cancelar"]').click()
        except (NoSuchElementException, ElementNotInteractableException):
            pass

    def not_following_suggestions(self, driver, wait):
        try:
            driver.find_element(By.XPATH, '//button[.="Ahora no"]').click()
        except (NoSuchElementException, TimeoutException):
            pass

class EFSGmailEndCasesCollection(EFSCollection):
    def __init__(self, driver, wait, **kwargs):
        super().__init__(driver, wait, **kwargs)
        self.efs_check_if_mail_inbox = EndpointFunctionStruct(
            regex=r"^https://mail.google.com/mail/u/0/#inbox$",
            func=self.check_if_mail_inbox
        )

    def check_if_mail_inbox(self, driver, wait):
        # Additional logic if needed when inbox is reached
        return True
