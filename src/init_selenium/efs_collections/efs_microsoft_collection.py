import time
from typing import Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import *

from init_selenium.efs_collections.efs_collection_std import EFSCollection
from init_selenium.templates import EndpointFunctionStruct
from init_selenium.const import NO_REGEX

class EFSMicrosoftCollection(EFSCollection):
    
    def __init__(self, driver, wait, mail, password, phone, **kwargs):
        super().__init__(driver, wait, mail, password, phone, **kwargs)

        self.efs_type_email = EndpointFunctionStruct(regex=NO_REGEX, func=self.type_email)
        self.efs_verif_other = EndpointFunctionStruct(regex=NO_REGEX, func=self.verif_with_other_mail)
        self.efs_type_password = EndpointFunctionStruct(regex=NO_REGEX, func=self.type_password)
        self.efs_passkey = EndpointFunctionStruct(regex=NO_REGEX, func=self.passkey_creation_interrupted)
        self.efs_session = EndpointFunctionStruct(regex=NO_REGEX, func=self.mantain_session)
        self.efs_type_phone = EndpointFunctionStruct(regex=NO_REGEX, func=self.type_phone)
        self.efs_verif_code = EndpointFunctionStruct(regex=NO_REGEX, func=self.check_if_verification_code)
        self.efs_not_saving = EndpointFunctionStruct(regex=NO_REGEX, func=self.not_saving_info)
        self.efs_not_following = EndpointFunctionStruct(regex=NO_REGEX, func=self.not_following_suggestions)

    def type_email(self, driver, wait):
        try:
            mail_box = wait.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="loginfmt"]')))
            mail_box.send_keys(self.mail + Keys.RETURN)
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass
        
    def verif_with_other_mail(self, driver, wait):
        try:
            # Check if Microsoft is asking for verification via other mail
            wait.until(ec.element_to_be_clickable((By.XPATH, '//span[.="Usar la contraseña" and @role="button"]'))).click()
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass

    def type_password(self, driver, wait):
        try:
            pwd_box = wait.until(ec.element_to_be_clickable((By.ID, 'passwordEntry')))
            pwd_box.send_keys(self.password + Keys.RETURN)
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass

    def passkey_creation_interrupted(self, driver, wait):
        try:
            wait.until(ec.element_to_be_clickable((By.XPATH, '//button[.="No"]'))).click()
        except (NoSuchElementException, TimeoutException):
            pass

    def mantain_session(self, driver, wait):
        try:
            # "Stay signed in?" prompt
            wait.until(ec.element_to_be_clickable((By.XPATH, '//button[.="No"]'))).click()
        except (NoSuchElementException, TimeoutException):
            pass
            
    def type_phone(self, driver, wait):
        try:
            tp_box = wait.until(ec.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="tel"]')))
            tp_box.send_keys(self.phone + Keys.RETURN)
        except (NoSuchElementException, TimeoutException):
            pass

    def check_if_verification_code(self, driver, wait):
        try:
            code_box = wait.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="otc"]')))
            code = input("Enter Microsoft confirmation code: ")
            code_box.send_keys(code + Keys.RETURN)
            time.sleep(2)
        except (NoSuchElementException, TimeoutException):
            pass

    def not_saving_info(self, driver, wait):
        try:
            driver.find_element(By.ID, 'idBtn_Back').click() # No button
        except (NoSuchElementException, ElementNotInteractableException):
            pass

    def not_following_suggestions(self, driver, wait):
        try:
            driver.find_element(By.ID, 'iShowSkip').click()
        except (NoSuchElementException, TimeoutException):
            pass

class EFSMicrosoftEndCasesCollection(EFSCollection):
    def __init__(self, driver, wait, **kwargs):
        super().__init__(driver, wait, **kwargs)
        self.efs_outlook_inbox = EndpointFunctionStruct(
            regex=r".*outlook\.live\.com.*",
            func=self.check_if_outlook_inbox
        )
        self.efs_try_later = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.try_later_error
        )

    def check_if_outlook_inbox(self, driver, wait):
        return True
    
    def try_later_error(self, driver, wait):
        try:
            # Checks for "Try again later" error message
            title = driver.find_element(By.CSS_SELECTOR, 'h1[data-testid="title"]')
            if "Inténtelo de nuevo más tarde" in title.text:
                return True
            return False
        except (NoSuchElementException, TimeoutException):
            return False
