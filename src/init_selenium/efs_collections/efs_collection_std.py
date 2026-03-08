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
    def __init__(self, driver: webdriver.Chrome, wait: WebDriverWait, **kwargs: Callable):
        self.driver = driver
        self.wait = wait
        self.funcs = kwargs
    
    def return_efss(self) -> EFSList:
        # efss = [attrib for attrib in vars(self).values() if isinstance(attrib, EndpointFunctionStruct)]
        
        # efss = []
        # for attrib in vars(self).values():
            # if isinstance(attrib, EndpointFunctionStruct):
            #     efss.append(attrib)
            # if hasattr(attrib, "regex") and hasattr(attrib, "func") and hasattr(attrib, "max_func_repetition"):
            #     efss.append(attrib)
        # FIXME: hay que ver pq no funciona lo de arriba o funciona solo para el ultimo endpoint
        efss = list(vars(self).values())[3:]
        return EFSList(**{"efss": efss})