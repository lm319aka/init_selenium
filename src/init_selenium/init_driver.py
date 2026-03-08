from init_selenium.langs import LANGUAGES
from init_selenium.const import WINDOW_MIN, WINDOW_MAX, SPANISH, ENGLISH_USA, NO_REGEX
from init_selenium.templates import EndpointFunctionStruct, EFSList
from init_selenium.endpoint_detection import EndpointFunctionCaller
from init_selenium.efs_collections.efs_gmail_collection import EFSGmailCollection, EFSGmailEndCasesCollection
from init_selenium.efs_collections.efs_microsoft_collection import EFSMicrosoftCollection, EFSMicrosoftEndCasesCollection
from init_selenium.langs import LanguageManager
import logging
from typing import Optional, Tuple, Dict
import time
import re
from pydantic import BaseModel
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
import chromedriver_autoinstaller
import undetected_chromedriver as uc
from webdriver_manager.core.manager import DriverManager

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import *

import tracemalloc
tracemalloc.start()

# Configure logging with a more detailed format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DriverInit:

    def __init__(self,
                 drivers_route: Optional[str] = None,
                 user_agent: Optional[str] = None,
                 language: Tuple[str, str] | LanguageManager = None,
                 force_install: bool = False
                 ):
        
        self.drivers_route = drivers_route
        self.user_agent = user_agent

        # Validate and set language
        if language is None:
            language = LanguageManager(ENGLISH_USA).lang.langcode
        elif isinstance(language, LanguageManager):
            self.language = language.lang.langcode
        else:
            self.language = language
        
        self.force_install = force_install
        # self.user_agent_json = "./driver_info/driver_data.json"

    @staticmethod
    def install_chrome_driver() -> str:
        """Installs and returns path to the latest compatible ChromeDriver"""
        logger.info("Installing ChromeDriver...")
        try:
            driver_path = chromedriver_autoinstaller.install()
            logger.info(f"ChromeDriver installed successfully at: {driver_path}")
            return driver_path
        except Exception as e:
            logger.error(f"Failed to install ChromeDriver: {e}")
            raise

    def create_driver(self,
                      window_size: str = WINDOW_MAX,
                      window_position: Tuple[int, int] = (0, 0),
                      sandbox_enabled: bool = True,
                      wait_time: int = 20,
                      notification_level: int = 2,
                      save_passwords: bool = False,
                      camouflage: bool = True,
                      web_security: bool = False,
                      undetectable: bool = False,
                      cookies: Optional[Dict[str, str]] = None,
                      initial_url: Optional[str] = None,
                      ) -> Tuple[webdriver.Chrome, WebDriverWait]:
        """
        Creates and configures a Chrome WebDriver instance with specified options
        Returns tuple of (WebDriver, WebDriverWait)
        """
        logger.info("Initializing Chrome WebDriver...")

        # Validate notification level
        if notification_level not in [0, 1, 2]:
            logger.error(f"Invalid notification level: {notification_level}")
            raise ValueError("Notification level must be 0, 1, or 2")

        # Install or use existing ChromeDriver
        driver_path = self.install_chrome_driver() if self.force_install or not self.drivers_route else self.drivers_route

        # Configure Chrome options
        options = Options()
        window_dimensions = (None, None)

        # Configure window size
        if window_size == WINDOW_MAX:
            options.add_argument("--start-maximized")
        elif window_size == WINDOW_MIN:
            options.add_argument("--headless")
        elif "x" in window_size:
            try:
                width, height = map(int, window_size.split("x"))
                window_dimensions = (width, height)
            except ValueError:
                logger.error(f"Invalid window size format: {window_size}")
                raise ValueError("Window size must be 'max', 'min', or 'WIDTHxHEIGHT'")

        # Add Chrome options
        if self.user_agent:
            options.add_argument(f"user-agent={self.user_agent}")

        if not web_security:
            options.add_argument("--disable-web-security")
        if not sandbox_enabled:
            options.add_argument("--no-sandbox")

        # Basic security and performance options
        chrome_arguments = [
            "--disable-extensions",
            "--disable-notifications",
            "--ignore-certificate-errors",
            "--log-level=3",
            "--allow-running-insecure-content",
            "--no-default-browser-check",
            "--no-first-run",
            "--no-proxy-server"
        ]
        for arg in chrome_arguments:
            options.add_argument(arg)

        # Anti-detection measures
        if camouflage:
            options.add_argument("--disable-blink-features=AutomationControlled")

        # Initialize driver
        try:
            if undetectable:
                # options.add_argument("user-data-dir=./")
                # options.add_experimental_option("detach", True)
                # options.add_experimental_option("excludeSwitches", ["enable-logging"])
                driver = uc.Chrome(options=options, driver_executable_path=driver_path)
            else:
                # Experimental options
                options.add_experimental_option("excludeSwitches", [
                    "enable-automation",
                    "ignore-certificate-errors",
                    "enable-logging"
                ])

                # Browser preferences
                options.add_experimental_option("prefs", {
                    "profile.default_content_setting_values.notifications": notification_level,
                    "intl.accept_languages": list(self.language),
                    "credentials_enable_service": save_passwords
                })

                service = Service(driver_path)
                driver = webdriver.Chrome(service=service, options=options)

            # Configure window dimensions if specified
            if all(window_dimensions):
                driver.set_window_size(*window_dimensions)
                driver.set_window_position(*window_position)

            wait = WebDriverWait(driver, wait_time)

            # Handle initial URL and cookies
            if initial_url:
                logger.info(f"Navigating to initial URL: {initial_url}")
                driver.get(initial_url)

            if cookies and cookies != {}:
                logger.info("Setting cookies...")
                for cookie in cookies:
                    driver.add_cookie(cookie)

            # if save_user_agent_data:
            #     with open(self.user_agent_json, "w") as ua_file:
            #         ua_file.write(json.dumps(self.user_agent))

            logger.info("Chrome WebDriver initialized successfully")
            return driver, wait

        except Exception as e:
            logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            raise

    def check_auth_fields(
            self,
            mail: str,
            phone: str,
    ):
        mail_regex = r"^\.?([\w\_-]+)@([a-z\.]+)(\.[a-z]+)\.?$"
        # phone_regex = r"^\+?(\d{1,3})\)?[- .]?\(?(\d{3})\)?[- .]?\d{3}[- .]\d{4}$"
        phone_regex = r"^\+?(\d{1,3})\)?\d{9}$"
        if not bool(re.search(mail_regex, mail)):
            logger.error(f"Invalid mail format for mail: {mail}")
            raise ValueError(f"Invalid mail format for mail: {mail}")
        
        if not bool(re.search(phone_regex, phone)):
            logger.error(f"Invalid phone format for phone: {phone}")
            raise ValueError(f"Invalid phone format for phone: {phone}")
        
    def detect_recovery_url(self, url: str):
        pattern = r"(?i)\brecoveryoptions\b"
        if re.search(pattern, url):
            return True
        else:
            return False
        
    def detect_home_address_url(self, url: str):
        pattern = r"(?i)\b(homeaddress)\b"
        if re.search(pattern, url):
            return True
        else:
            return False

    def pass_gmail_login(
            self,
            new_driver: uc.Chrome, #| webdriver.Chrome,
            new_wt: WebDriverWait,
            mail: str,
            password: str,
            phone: str
        ):
        """
        Pass Gmail login using the provided email and password.
        IMPORTANT: This method will work only if driver is already in gmail login page,
        otherwise it won't work.

        Args:
            new_driver: A new instance of the webdriver.Chrome class.
            new_wt: A new instance of the WebDriverWait class.
            mail: The email address to use for logging in.
            password: The password to use for logging in.
            phone: The phone number associated with the account (if required).

        Returns:
            A tuple containing the new webdriver and WebDriverWait instances.

        Raises:
            Exception: If there are too many attempts to log in.
        """

        # Check auth fields like mail and phone are valid
        self.check_auth_fields(mail=mail, phone=phone)
        
        # FUNCTION DECLARATION
        def type_email(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Replace 'input_selector' with the actual selector for Gemini AI's input box.
            try:
                mail_box = new_driver.find_element(By.CSS_SELECTOR, 'input[name="identifier"]')
                mail_box.send_keys(mail)
                mail_box.send_keys(Keys.RETURN)  # Simulate pressing Enter to submit the query.
                time.sleep(2)  # Wait for page to respond.
            except (NoSuchElementException, TimeoutException):
                pass

        def type_password(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Find the password input box and enter the password.
            try:
                pwd_box = new_wt.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="Passwd"]')))
                pwd_box.send_keys(password)
                pwd_box.send_keys(Keys.RETURN)
                time.sleep(2)  # Wait for page to respond.
            except (NoSuchElementException, TimeoutException):
                pass

        def type_phone(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Telephone input box
            try:
                tp_box = new_wt.until(ec.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="tel"]')))
                tp_box.send_keys(phone)
                tp_box.send_keys(Keys.RETURN)
            except (NoSuchElementException, TimeoutException):
                pass

        def check_if_2steps_verif_suggested(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # See if mobile identity verification is required
            time.sleep(2)
            while 1:
                try:
                    vrf = new_wt.until(ec.presence_of_element_located((By.XPATH, '//span[.="Verificación en dos pasos"]')))
                    print(vrf.text)
                    time.sleep(2)
                except (NoSuchElementException, TimeoutException):
                    break

        def check_if_recovery_options_suggested(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # see if recovery options
            if self.detect_recovery_url(new_driver.current_url):
                cancel_button = new_wt.until(ec.element_to_be_clickable((By.XPATH, '//div[.="Cancelar"]')))
                cancel_button.click()

        def check_if_home_address_suggested(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # stablish home address
            if self.detect_home_address_url(new_driver.current_url):
                # skip_button = new_wt.until(ec.element_to_be_clickable((By.XPATH, '//div[.="Saltar"]')))
                skip_button = new_wt.until(ec.element_to_be_clickable((By.XPATH, '//button[aria-label="Saltar"]')))
                skip_button.click()

                # if we wanna type addrs
                # if address:
                    # addrs_box = new_wt.until(ec.element_to_be_clickable((By.ID, 'c4')))
                    # addrs_box.send_keys(address)
                    # addrs_box.send_keys(Keys.RETURN)
                    # time.sleep(2)
                    
        def check_if_too_many_attempts(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # check if too many attempts:
            try:
                new_driver.find_element(By.XPATH, '//span[.="Too many attempts. Please try again later."]')
                # print("too many attempts")
                # time.sleep(5)
                new_driver.quit()
                raise Exception("Too many attempts")
                # return
            except (NoSuchElementException, TimeoutException, InvalidElementStateException):
                pass
            
        def check_if_verification_code(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # if case pin code is required
            try:
                code_box = new_wt.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input#idvPin')))
                # Confirmation code input box
                code = input("Enter confirmation code: ")

                # send button xpath (just in case): //button[.="Enviar"]
                code_box.send_keys(code)
                code_box.send_keys(Keys.RETURN)

                time.sleep(2)
            except (NoSuchElementException, InvalidSelectorException, TimeoutException) as e:
                pass

        def check_if_capcha(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
                        # check if we are in captcha page
            while 1:
                curr_url = new_driver.current_url

                try:
                    url_part = curr_url[:29]
                except IndexError:
                    break

                are_we_in_captcha = lambda: ("https://www.google.com/sorry/" == url_part) or ("https://accounts.google.com/v" == url_part)
                print("part:", url_part)
                print(are_we_in_captcha())

                if len(curr_url) < 29:
                    break

                if are_we_in_captcha():
                    time.sleep(1)
                else:
                    # confirm we are not in captcha
                    time.sleep(1)
                    if not are_we_in_captcha():
                        break

                print("do captcha")
                print("curr:", curr_url)

        def not_saving_info(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # cancel saving any info about our account
            try:
                new_driver.find_element(By.XPATH, '//button[.="Cancelar"]').click()
            except (NoSuchElementException, InvalidSelectorException, ElementNotInteractableException):
                pass

        def check_if_mail_inbox(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            pass


        def not_following_suggestions(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # don't follow suggestions
            try:
                new_driver.find_element(By.XPATH, '//button[.="Ahora no"]').click()
            except (NoSuchElementException, InvalidSelectorException):
                pass

        # Create efss

        gmail_end_cases = EFSGmailEndCasesCollection(
            driver=new_driver,
            wait=new_wt,
            check_if_mail_inbox=check_if_mail_inbox,
        )

        gmail_efss = EFSGmailCollection(
            driver=new_driver, 
            wait=new_wt,
            type_email=type_email,
            type_password=type_password,
            type_phone=type_phone,
            check_if_2steps_verif_suggested=check_if_2steps_verif_suggested,
            check_if_recovery_options_suggested=check_if_recovery_options_suggested,
            check_if_home_address_suggested=check_if_home_address_suggested,
            check_if_too_many_attempts=check_if_too_many_attempts,
            check_if_verification_code=check_if_verification_code,
            check_if_capcha=check_if_capcha,
            not_saving_info=not_saving_info,
            not_following_suggestions=not_following_suggestions
            )

        # Try to login
        try:
            list_end_cases = gmail_end_cases.return_efss()
            list_efss = gmail_efss.return_efss()
            # create function caller
            caller = EndpointFunctionCaller(
                driver=new_driver, 
                wait=new_wt, 
                end_cases=list_end_cases, 
                efss=list_efss
            )
            caller.loop()
        except Exception as e:
            logger.error(f"Error in pass_gmail_login: {e}")
            raise Exception(f"Error in pass_gmail_login: {e}")

        return new_driver, new_wt

    def pass_microsoft_login(
            self,
            new_driver: uc.Chrome, #| webdriver.Chrome,
            new_wt: WebDriverWait,
            mail: str,
            password: str,
            phone: str
        ):
        """
        Pass Microsoft login using the provided email and password.
        IMPORTANT: This method will work only if driver is already in microsoft login page,
        otherwise it won't work.

        Args:
            new_driver: A new instance of the webdriver.Chrome class.
            new_wt: A new instance of the WebDriverWait class.
            mail: The email address to use for logging in.
            password: The password to use for logging in.
            phone: The phone number associated with the account (if required).

        Returns:
            A tuple containing the new webdriver and WebDriverWait instances.

        Raises:
            Exception: If there are too many attempts to log in.
        """

        # Check auth fields like mail and phone are valid
        self.check_auth_fields(mail=mail, phone=phone)
        
        # FUNCTION DECLARATION
        def type_email(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            try:
                mail_box = new_wt.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="loginfmt"]')))
                mail_box.send_keys(mail)
                mail_box.send_keys(Keys.RETURN)
                time.sleep(2)
            except (NoSuchElementException, TimeoutException):
                pass
        
        def verif_with_other_mail(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Placeholder for Microsoft verification with other mail
            write_code = False
            if write_code:
                code = input("Enter Microsoft confirmation code: ")
                new_wt.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'div[data-testid="proof-confirmation-email-input"]'))).send_keys(code + Keys.RETURN)
                # confirmation button: button[data-testid="primaryButton"]
            else:
                new_wt.until(ec.element_to_be_clickable((By.XPATH, '//span[.="Usar la contraseña" and @role="button"]'))).click()
            time.sleep(2)

        def type_password(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            try:
                pwd_box = new_wt.until(ec.element_to_be_clickable((By.ID, 'passwordEntry')))
                pwd_box.send_keys(password)
                pwd_box.send_keys(Keys.RETURN)
                time.sleep(2)
            except (NoSuchElementException, TimeoutException):
                pass

        def passkey_creation_interrupted(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            new_wt.until(ec.element_to_be_clickable((By.XPATH, '//button[.="No"]'))).click()

        def mantain_session(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            stay_signed = False
            if stay_signed:
                new_wt.until(ec.element_to_be_clickable((By.XPATH, '//button[.="Sí"]'))).click()
            else:
                new_wt.until(ec.element_to_be_clickable((By.XPATH, '//button[.="No"]'))).click()
            
        def type_phone(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            try:
                tp_box = new_wt.until(ec.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="tel"]')))
                tp_box.send_keys(phone)
                tp_box.send_keys(Keys.RETURN)
            except (NoSuchElementException, TimeoutException):
                pass

        def check_if_2steps_verif_suggested(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Placeholder for Microsoft 2-step verification detection
            time.sleep(2)

        def check_if_recovery_options_suggested(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Placeholder for Microsoft recovery options detection
            pass

        def check_if_home_address_suggested(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Placeholder for Microsoft home address detection
            pass
                    
        def check_if_too_many_attempts(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Placeholder for Microsoft too many attempts detection
            pass
            
        def check_if_verification_code(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            try:
                # Common selector for Microsoft verification code
                code_box = new_wt.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="otc"]')))
                code = input("Enter Microsoft confirmation code: ")
                code_box.send_keys(code)
                code_box.send_keys(Keys.RETURN)
                time.sleep(2)
            except (NoSuchElementException, InvalidSelectorException, TimeoutException):
                pass

        def check_if_capcha(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            # Placeholder for Microsoft captcha detection
            pass

        def not_saving_info(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            try:
                # Microsoft "Stay signed in?" prompt
                new_driver.find_element(By.ID, 'idBtn_Back').click() # No button
            except (NoSuchElementException, InvalidSelectorException, ElementNotInteractableException):
                pass

        def not_following_suggestions(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            try:
                new_driver.find_element(By.ID, 'iShowSkip').click()
            except (NoSuchElementException, InvalidSelectorException):
                pass

        def check_if_outlook_inbox(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            return True
        
        def try_later_error(new_driver: webdriver.Chrome | uc.Chrome, new_wt: WebDriverWait):
            try:
                if new_wt.until(ec.text_to_be_present_in_element((By.CSS_SELECTOR, 'h1[data-testid="title"]'), 'Inténtelo de nuevo más tarde')):
                    return True
                else:
                    return False
            except (NoSuchElementException, TimeoutException):
                return False
        # Create efss

        microsoft_end_cases = EFSMicrosoftEndCasesCollection(
            driver=new_driver,
            wait=new_wt,
            check_if_outlook_inbox=check_if_outlook_inbox,
            try_later_error=try_later_error
        )

        microsoft_efss = EFSMicrosoftCollection(
            driver=new_driver, 
            wait=new_wt,
            type_email=type_email,
            verif_with_other_mail=verif_with_other_mail,
            type_password=type_password,
            passkey_creation_interrupted=passkey_creation_interrupted,
            mantain_session=mantain_session,
            type_phone=type_phone,
            check_if_2steps_verif_suggested=check_if_2steps_verif_suggested,
            check_if_recovery_options_suggested=check_if_recovery_options_suggested,
            check_if_home_address_suggested=check_if_home_address_suggested,
            check_if_too_many_attempts=check_if_too_many_attempts,
            check_if_verification_code=check_if_verification_code,
            check_if_capcha=check_if_capcha,
            not_saving_info=not_saving_info,
            not_following_suggestions=not_following_suggestions
            )

        # Try to login
        try:
            list_end_cases = microsoft_end_cases.return_efss()
            list_efss = microsoft_efss.return_efss()
            # create function caller
            caller = EndpointFunctionCaller(
                driver=new_driver, 
                wait=new_wt, 
                end_cases=list_end_cases, 
                efss=list_efss
            )
            caller.loop()
        except Exception as e:
            logger.error(f"Error in pass_microsoft_login: {e}")
            raise Exception(f"Error in pass_microsoft_login: {e}")

        return new_driver, new_wt

        # check if driver url is a gmail login page. Examples of gmail login urls:
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?state=954a4d12-ee91-4878-bb5b-39a552d29ab7&access_type=offline&prompt=consent&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.email%20https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.profile&response_type=code&client_id=779010036194-lf6spugv22vvj41pqjdj4d8k2tq7o5fd.apps.googleusercontent.com&redirect_uri=https%3A%2F%2Fwww.canva.com%2Foauth%2Fauthorized%2Fgoogle&service=lso&o2v=2&flowName=GeneralOAuthFlow
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?gsiwebsdk=3&client_id=1062961139910-l2m55cb9h51u5cuc9c56eb3fevouidh9.apps.googleusercontent.com&scope=openid%20profile%20email&redirect_uri=storagerelay%3A%2F%2Fhttps%2Fclaude.ai%3Fid%3Dauth472406&prompt=consent&access_type=offline&response_type=code&include_granted_scopes=true&enable_granular_consent=true&service=lso&o2v=2&flowName=GeneralOAuthFlow
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?gsiwebsdk=3&client_id=124072386181-eogtmmv0qose5ovudl946d83miv1ia89.apps.googleusercontent.com&scope=openid%20email%20profile&redirect_uri=storagerelay%3A%2F%2Fhttps%2Fes.khanacademy.org%3Fid%3Dauth927739&prompt=consent&access_type=offline&response_type=code&include_granted_scopes=true&enable_granular_consent=true&service=lso&o2v=2&flowName=GeneralOAuthFlow
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?response_type=code&client_id=455662147616-fai32tqkrc0mqkouoe6l0suk287lkb1k.apps.googleusercontent.com&state=eyJ0b2tlbiI6IjBwN2t4YnlCSUs0anJCbWdqLWVmV3ciLCJtZXRhZGF0YSI6eyJwcm9tcHRPbkR1cGxpY2F0ZUVtYWlsIjoidHJ1ZSIsImludGVudGlvbiI6InNpZ24taW4ifX0&code_challenge=cz8bcFWivS3eJQsEE-XztVxDrXdCa4RrTBJeclcqWQg&code_challenge_method=S256&redirect_uri=https%3A%2F%2Faccounts.x.ai%2Fexchange-token%2F&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.email%20https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.profile&prompt=select_account&service=lso&o2v=2&flowName=GeneralOAuthFlow
