from init_selenium.langs import LANGUAGES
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

# Constants for window sizes and language preferences
WINDOW_MIN = "min"
WINDOW_MAX = "max"
SPANISH = "Spanish-Spain"
ENGLISH_USA = "English-USA"


class Language(BaseModel):
    name: str
    langcode: tuple[str, str]


class LanguageManager:
    """Handles browser language settings using a JSON configuration file"""

    def __init__(self, lang: str):
        """
        Initialize a LanguageManager instance for a given language.

        Parameters:
            lang (str): Name of the language to set in the browser.

        Attributes:
            lang (Language): A Language instance containing the language name and language code.
        """
        self.__separator = ","
        self.lang: Language = self.__get_lang(lang)

    def __get_lang(self, lang: str) -> Language:
        return Language(**{"name": lang, 
                           "langcode": self.__get_language_code(lang=lang)
                           })

    def __get_language_code(self, lang: str) -> Tuple[str, str]:
        """
        Retrieves language code from JSON configuration
        Returns tuple of (language_code, language_code)
        """

        lang_label: str = LANGUAGES["langs"].get(lang, None)

        if lang_label is None:
            raise KeyError(f"Language '{self.langcode}' not found in configuration")

        if self.__separator not in lang_label:
            # Extract primary language code
            primary_lang = lang_label.strip()
            return primary_lang, primary_lang
        else:
            try:
                # Extract primary and secondary language codes
                primary_lang, secondary_lang = lang_label.split(self.__separator)
                return primary_lang.strip(), secondary_lang.strip()
            except ValueError:
                raise ValueError(f"Invalid language label: {lang_label}")


class DriverInit:

    def __init__(self,
                 drivers_route: Optional[str] = None,
                 user_agent: Optional[str] = None,
                 language: Tuple[str, str] | LanguageManager = ENGLISH_USA,
                 force_install: bool = False
                 ):
        self.drivers_route = drivers_route
        self.user_agent = user_agent

        if isinstance(language, LanguageManager):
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
        
    def mail_inbox(self, url: str):
        # https://mail.google.com/mail/u/0/#inbox
        # pattern = r"(?i)\binbox\b"
        # if re.search(pattern, url):
        #     return True
        # else:
        #     return False
        return url == "https://mail.google.com/mail/u/0/#inbox"
        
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

        # hay que dividir los diferentes endpoints en funciones que los detecten en base a la url actual
        #  y realicen las operaciones necesarias, asi se elimina la complejidad secuencial y 
        #  se evita tener que usar tantos ifs y simular diferentes supuestos, así es mas fácil de entender el código y de expandirlo
        # (ya que añadir una nueva funcionalidad implicaria unicamente añadir una funcion en la pila de llamadas que detecte 
        #  si nos encontramos en el endpoint deseado y realice las operaciones correspondientes, en la pila de llamadas se ejecutan 
        # de una en una estas funciones de deteccion de endpoints, hasta que finalice el logeo o suceda un error)

        # check if driver url is a gmail login page. Examples of gmail login urls:
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?state=954a4d12-ee91-4878-bb5b-39a552d29ab7&access_type=offline&prompt=consent&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.email%20https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.profile&response_type=code&client_id=779010036194-lf6spugv22vvj41pqjdj4d8k2tq7o5fd.apps.googleusercontent.com&redirect_uri=https%3A%2F%2Fwww.canva.com%2Foauth%2Fauthorized%2Fgoogle&service=lso&o2v=2&flowName=GeneralOAuthFlow
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?gsiwebsdk=3&client_id=1062961139910-l2m55cb9h51u5cuc9c56eb3fevouidh9.apps.googleusercontent.com&scope=openid%20profile%20email&redirect_uri=storagerelay%3A%2F%2Fhttps%2Fclaude.ai%3Fid%3Dauth472406&prompt=consent&access_type=offline&response_type=code&include_granted_scopes=true&enable_granular_consent=true&service=lso&o2v=2&flowName=GeneralOAuthFlow
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?gsiwebsdk=3&client_id=124072386181-eogtmmv0qose5ovudl946d83miv1ia89.apps.googleusercontent.com&scope=openid%20email%20profile&redirect_uri=storagerelay%3A%2F%2Fhttps%2Fes.khanacademy.org%3Fid%3Dauth927739&prompt=consent&access_type=offline&response_type=code&include_granted_scopes=true&enable_granular_consent=true&service=lso&o2v=2&flowName=GeneralOAuthFlow
        # https://accounts.google.com/o/oauth2/v2/auth/oauthchooseaccount?response_type=code&client_id=455662147616-fai32tqkrc0mqkouoe6l0suk287lkb1k.apps.googleusercontent.com&state=eyJ0b2tlbiI6IjBwN2t4YnlCSUs0anJCbWdqLWVmV3ciLCJtZXRhZGF0YSI6eyJwcm9tcHRPbkR1cGxpY2F0ZUVtYWlsIjoidHJ1ZSIsImludGVudGlvbiI6InNpZ24taW4ifX0&code_challenge=cz8bcFWivS3eJQsEE-XztVxDrXdCa4RrTBJeclcqWQg&code_challenge_method=S256&redirect_uri=https%3A%2F%2Faccounts.x.ai%2Fexchange-token%2F&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.email%20https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fuserinfo.profile&prompt=select_account&service=lso&o2v=2&flowName=GeneralOAuthFlow
        
        self.check_auth_fields(mail=mail, phone=phone)
        
        # wt.until(ec.presence_of_element_located((By.CSS_SELECTOR, 'input[name="identifier"]'))).send_keys(mail)
        # time.sleep(1)
        # wt.until(ec.presence_of_element_located((By.XPATH, '//span[.="Siguiente"]'))).click()
        # time.sleep(1)
        # wt.until(ec.presence_of_element_located((By.CSS_SELECTOR, 'input[name="Passwd"]'))).send_keys(password)
        # time.sleep(1)
        # wt.until(ec.presence_of_element_located((By.XPATH, '//span[.="Siguiente"]'))).click()
        # time.sleep(2)

        # if True:
        try:
            # Replace 'input_selector' with the actual selector for Gemini AI's input box.
            try:
                mail_box = new_driver.find_element(By.CSS_SELECTOR, 'input[name="identifier"]')
                mail_box.send_keys(mail)
                mail_box.send_keys(Keys.RETURN)  # Simulate pressing Enter to submit the query.
                time.sleep(2)  # Wait for page to respond.
            except (NoSuchElementException, TimeoutException):
                pass

            # Find the password input box and enter the password.
            try:
                pwd_box = new_wt.until(ec.element_to_be_clickable((By.CSS_SELECTOR, 'input[name="Passwd"]')))
                pwd_box.send_keys(password)
                pwd_box.send_keys(Keys.RETURN)
                time.sleep(2)  # Wait for page to respond.
            except (NoSuchElementException, TimeoutException):
                pass
            # input("Press Enter to continue...")
            # Telephone input box
            try:
                tp_box = new_wt.until(ec.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="tel"]')))
                tp_box.send_keys(phone)
                tp_box.send_keys(Keys.RETURN)
            except (NoSuchElementException, TimeoutException):
                pass

            # see if recovery options
            if self.detect_recovery_url(new_driver.current_url):
                cancel_button = new_wt.until(ec.element_to_be_clickable((By.XPATH, '//div[.="Cancelar"]')))
                cancel_button.click()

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

            # See if mobile identity verification is required
            time.sleep(2)
            while 1:
                try:
                    vrf = new_wt.until(ec.presence_of_element_located((By.XPATH, '//span[.="Verificación en dos pasos"]')))
                    print(vrf.text)
                    time.sleep(2)
                except (NoSuchElementException, TimeoutException):
                    break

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

            while 1:
                curr_url = new_driver.current_url
                # check if we are in captcha page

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

            try:
                # cancel saving any info about our account
                new_driver.find_element(By.XPATH, '//button[.="Cancelar"]').click()
            except (NoSuchElementException, InvalidSelectorException, ElementNotInteractableException):
                pass
            try:
                # not follow suggestions
                new_driver.find_element(By.XPATH, '//button[.="Ahora no"]').click()
            except (NoSuchElementException, InvalidSelectorException):
                pass

        except Exception as e:
            new_driver.quit()
            raise Exception(e)
        # input("Press Enter to continue...")

        # new_driver.quit()
        return new_driver, new_wt


if __name__ == "__main__":
    try:
    # if True:
        initializer = DriverInit(language=LanguageManager(SPANISH))
        _driver, _wait = initializer.create_driver(
            window_size=WINDOW_MAX,
            undetectable=True
        )
        # _driver.get("https://www.google.com/")
        initializer.pass_gmail_login(_driver, _wait, "5x4xK@example.com", "password", "+34123456789")
        input("Press Enter to continue...")
        _driver.quit()

    except Exception as e:
        logger.error(f"Error in main execution: {e}")
    finally:
        _driver.quit()
