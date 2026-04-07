from init_selenium.langs import LANGUAGES, LanguageManager
from init_selenium.const import WINDOW_MIN, WINDOW_MAX, SPANISH, ENGLISH_USA, NO_REGEX
from init_selenium.templates import EndpointFunctionStruct, EFSList
from init_selenium.endpoint_detection import EndpointFunctionCaller
from init_selenium.efs_collections.efs_gmail_collection import EFSGmailCollection, EFSGmailEndCasesCollection
from init_selenium.efs_collections.efs_microsoft_collection import EFSMicrosoftCollection, EFSMicrosoftEndCasesCollection
import logging
import re
import time
from typing import Optional, Tuple, Dict

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
import undetected_chromedriver as uc

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import *

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DriverInit:
    def __init__(self,
                 drivers_route: Optional[str] = None,
                 user_agent: Optional[str] = None,
                 language: Tuple[str, str] | LanguageManager = None,
                 force_install: bool = False):
        self.drivers_route = drivers_route
        self.user_agent = user_agent
        self.force_install = force_install

        if language is None:
            self.language = LanguageManager(ENGLISH_USA).lang.langcode
        elif isinstance(language, LanguageManager):
            self.language = language.lang.langcode
        else:
            self.language = language

    def _get_driver_path(self) -> str:
        """Centralized driver path management using webdriver_manager"""
        if self.drivers_route and not self.force_install:
            return self.drivers_route
        logger.info("Installing/Updating ChromeDriver via WebDriverManager...")
        return ChromeDriverManager().install()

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
                      initial_url: Optional[str] = None) -> Tuple[webdriver.Chrome, WebDriverWait]:
        
        logger.info("Initializing Chrome WebDriver...")
        driver_path = self._get_driver_path()
        options = Options()

        # Window configuration
        if window_size == WINDOW_MAX:
            options.add_argument("--start-maximized")
        elif window_size == WINDOW_MIN:
            options.add_argument("--headless")
        elif "x" in window_size:
            width, height = map(int, window_size.split("x"))
            options.add_argument(f"--window-size={width},{height}")

        if self.user_agent:
            options.add_argument(f"user-agent={self.user_agent}")

        if not web_security:
            options.add_argument("--disable-web-security")
        if not sandbox_enabled:
            options.add_argument("--no-sandbox")

        # Essential flags for stability and performance
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-notifications")
        options.add_argument("--ignore-certificate-errors")
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")

        if camouflage:
            options.add_argument("--disable-blink-features=AutomationControlled")

        try:
            if undetectable:
                driver = uc.Chrome(options=options, driver_executable_path=driver_path)
            else:
                options.add_experimental_option("prefs", {
                    "profile.default_content_setting_values.notifications": notification_level,
                    "intl.accept_languages": ",".join(self.language) if isinstance(self.language, tuple) else self.language,
                    "credentials_enable_service": save_passwords
                })
                service = Service(driver_path)
                driver = webdriver.Chrome(service=service, options=options)

            if "x" in window_size:
                driver.set_window_position(*window_position)

            wait = WebDriverWait(driver, wait_time)

            if initial_url:
                driver.get(initial_url)

            if cookies:
                for name, value in cookies.items():
                    driver.add_cookie({'name': name, 'value': value})

            logger.info("Chrome WebDriver initialized successfully")
            return driver, wait

        except Exception as e:
            logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            raise

    def check_auth_fields(self, mail: str, phone: str):
        mail_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        phone_regex = r"^\+?\d{9,15}$"
        if not re.match(mail_regex, mail):
            raise ValueError(f"Invalid mail format: {mail}")
        if not re.match(phone_regex, phone):
            raise ValueError(f"Invalid phone format: {phone}")

    def pass_gmail_login(self, driver: uc.Chrome, wait: WebDriverWait, mail: str, password: str, phone: str):
        self.check_auth_fields(mail, phone)
        
        gmail_end_cases = EFSGmailEndCasesCollection(driver=driver, wait=wait)
        gmail_efss = EFSGmailCollection(driver=driver, wait=wait, mail=mail, password=password, phone=phone)

        caller = EndpointFunctionCaller(
            driver=driver, 
            wait=wait, 
            end_cases=gmail_end_cases.return_efss(), 
            efss=gmail_efss.return_efss()
        )
        return caller.loop()

    def pass_microsoft_login(self, driver: uc.Chrome, wait: WebDriverWait, mail: str, password: str, phone: str):
        self.check_auth_fields(mail, phone)
        
        microsoft_end_cases = EFSMicrosoftEndCasesCollection(driver=driver, wait=wait)
        microsoft_efss = EFSMicrosoftCollection(driver=driver, wait=wait, mail=mail, password=password, phone=phone)

        caller = EndpointFunctionCaller(
            driver=driver, 
            wait=wait, 
            end_cases=microsoft_end_cases.return_efss(), 
            efss=microsoft_efss.return_efss()
        )
        return caller.loop()
