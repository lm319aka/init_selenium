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

from init_selenium.templates import EndpointFunctionStruct, EFSList
from typing import Callable

class EFSCollection:
    def __init__(self, 
                 driver: webdriver.Chrome, 
                 wait: WebDriverWait, 
                 mail: str = None, 
                 password: str = None, 
                 phone: str = None,
                 **kwargs: Callable):
        self.driver = driver
        self.wait = wait
        self.mail = mail
        self.password = password
        self.phone = phone
        self.funcs = kwargs
    
    def return_efss(self) -> EFSList:
        """Dynamically collects all EndpointFunctionStruct attributes from the instance."""
        efss = []
        for attr_name in dir(self):
            attr_value = getattr(self, attr_name)
            if isinstance(attr_value, EndpointFunctionStruct):
                efss.append(attr_value)
        return EFSList(efss=efss)