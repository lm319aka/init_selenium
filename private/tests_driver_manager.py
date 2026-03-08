import sys
from private_const import MAIN_DIR, TESTING_MAIL, TESTING_MAIL_PWD, TESTING_PHONE
# your path in here
sys.path.append("C:\\CODE_FOLDER\\init_selenium\\src")
import unittest
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import WebDriverException
from init_selenium.init_driver import DriverInit, LanguageManager, WINDOW_MAX, ENGLISH_USA

# Configure logging with a more detailed format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TestDriverManager(unittest.TestCase):
    driver = None
    wait = None

    def setUp(self):
        """Initialize the driver before each test. Adapt to several possible return types."""
        # if DriverInit is None:
            # self.skipTest("No compatible driver factory available in src.init_selenium.init_driver")

        # prefer new API (DriverInit). Build initializer with language if applicable.
        # try:
        # Create a LanguageManager instance for English USA
        lang_manager = LanguageManager(ENGLISH_USA)
        # Initialize driver with custom language
        self.driver_init = DriverInit(language=lang_manager)
        result = self.driver_init.create_driver(window_size=WINDOW_MAX, undetectable=True)
        self.driver, self.wait = result
        # except Exception as e:
            # If driver cannot be created in this environment, skip tests
            # self.skipTest(f"Could not create driver: {e}")

        # Normalize different possible return shapes:
        # - (driver, wait)
        # - object with .driver and .wait
        # - plain webdriver -> create WebDriverWait
        # if isinstance(result, tuple) and len(result) >= 1:
        #     self.driver = result[0]
        #     if len(result) >= 2:
        #         self.wait = result[1]
        # elif hasattr(result, "driver") and hasattr(result, "wait"):
        #     self.driver, self.wait = result
        # else:
        #     # assume it's a webdriver instance
        #     self.driver = result
        #     try:
        #         self.wait = WebDriverWait(self.driver, 10)
        #     except Exception as e:
        #         logger.error("Failed to create WebDriverWait: %s", e)

    def test_basic_driver_functionality(self):
        """Test if driver can navigate and basic title check"""
        try:
            self.driver.get("https://example.com")
            title = self.driver.title or ""
            self.assertTrue(len(title) > 0, "Page should have a title")
        except WebDriverException as e:
            self.skipTest(f"WebDriver not usable in this environment: {e}")

    def test_find_element_on_python_org(self):
        """Try to load python.org and find a stable element"""
        try:
            self.driver.get("https://www.python.org")
            wait = self.wait or WebDriverWait(self.driver, 10)
            elem = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "a#start-shell, div.introduction"))
            )
            logger.info("Found element text: %s", getattr(elem, "text", "")[:200])
            self.assertIsNotNone(elem)
        except Exception as e:
            logger.error("Test failed: %s", e)
            raise

    def test_user_agent_detection_page(self):
        """Visit a user-agent detection page and assert presence of a detected value"""
        try:
            self.driver.get("https://www.whatismybrowser.com/detect/what-is-my-user-agent/")
            wait = self.wait or WebDriverWait(self.driver, 10)
            ua_elem = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#detected_value, .detected-result")))
            self.assertTrue(ua_elem.text and len(ua_elem.text) > 5, "User agent should be present")
            logger.info("Detected user agent: %s", ua_elem.text.strip())
        except Exception as e:
            logger.error("Test failed: %s", e)
            raise

    def test_cookies_handling(self):
        """Test cookie handling capabilities on example.com (stable domain)"""
        try:
            self.driver.get("https://example.com")
            test_cookie = {"name": "test_cookie", "value": "test_value"}
            # set cookie for current domain
            self.driver.add_cookie(test_cookie)
            cookie = self.driver.get_cookie("test_cookie")
            self.assertIsNotNone(cookie)
            self.assertEqual(cookie.get("value"), "test_value")
        except Exception as e:
            logger.error("Test failed: %s", e)
            raise
    
    def test_mail_and_phone_checking(self):
        """Test mail and phone number detection"""

    #     datos_validos = {
    #     "juan.perez123@example.com": "+34 612 345 678",
    #     "maria.lopez@testmail.org": "+34 699 123 456",
    #     "carlos_89@correo.net": "+34 688 987 654",
    #     "ana.gomez@demo.co": "+34 677 111 222",
    #     "pedro123@fakemail.com": "+34 666 333 444",
    #     "lucia.martin@prueba.es": "+34 655 444 555",
    #     "roberto.sanchez@ejemplo.info": "+34 644 555 666",
    #     "sofia_fernandez@correo.io": "+34 633 666 777",
    #     "david.ruiz@dominio.xyz": "+34 622 777 888",
    #     "laura.torres@correo.fake": "+34 611 888 999"
    # }
        datos_invalidos = {
            "juan.perez123example.com": "612345678",                  # Falta @, sin prefijo
            "maria.lopez@.org": "+34 69912345",                       # Dominio incompleto, número corto
            "carlos_89@correo": "+34 688 9876 5432",                  # Sin TLD, número largo
            "ana.gomez@demo..co": "+34-677-111-22a",                  # Doble punto, letra en número
            "pedro123@fakemail,com": "+34 666 333",                   # Coma en vez de punto, número incompleto
            "lucia.martin@prueba@es": "+34 655 444 555 666",          # Doble @, exceso de dígitos
            "roberto.sanchez@ejemplo": "+34 644555666!",              # Sin TLD, carácter especial
            "sofia_fernandez@correo.": "+34 633 666 77",              # Punto final sin TLD, falta dígito
            "david.ruiz@dominio.c": "+34622777888",                   # TLD corto, sin espacios
            "laura.torres@correo.fake.": "0034 611 888 999"           # Punto final sobrante, prefijo alternativo
        }
        try:
            for mail, phone in datos_invalidos.items():
                self.driver_init.pass_gmail_login(self.driver, 
                                                self.wait, 
                                                mail, 
                                                "password", 
                                                phone)
        except ValueError:
            pass

    def test_gmail_login(self):
        """Test gmail login with valid credentials"""

        # first go to gmail login
        self.driver.get("https://mail.google.com/mail/u/0/")

        # try to login
        try:
            dr, wt = self.driver_init.pass_gmail_login(
                new_driver=self.driver, 
                new_wt=self.wait, 
                mail=TESTING_MAIL, 
                password=TESTING_MAIL_PWD, 
                phone=TESTING_PHONE
            )
            print(
                f"Driver: {dr}, Wait: {wt}"
            )
        except Exception as e:
            logger.error("Test failed: %s", e)

    def tearDown(self):
        """Clean up after each test"""
        try:
            if getattr(self, "driver", None):
                self.driver.quit()
        except Exception:
            pass

if __name__ == "__main__":
    # unittest.main()

    suite = unittest.TestSuite()
    suite.addTest(TestDriverManager("test_gmail_login"))
    runner = unittest.TextTestRunner()
    runner.run(suite)