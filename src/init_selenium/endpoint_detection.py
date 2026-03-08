from init_selenium.templates import EndpointFunctionStruct, EFSList
from init_selenium.const import NO_REGEX
import re, time
from typing import Callable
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


class EndpointFunctionCaller:

    def __init__(self, 
                 driver: webdriver.Chrome, 
                 wait: WebDriverWait,
                 end_cases: EndpointFunctionStruct | EFSList,
                 efss: EFSList,
                 max_non_stop_loop_iter: int = None,
                 ):

        """
        Initializes an EndpointFunctionCaller instance

        Parameters:
            driver (webdriver.Chrome): The Chrome WebDriver instance to use
            wait (WebDriverWait): The WebDriverWait instance to use
            end_case (EndpointFunctionStruct): The EndpointFunctionStruct that will exit the loop if detected
            efss (EFSList): The list of EndpointFunctionStructs to call in a loop
            max_non_stop_loop_iter (int): The maximum number of iterations to perform in the loop before 
            stopping automatically to avoid an infinite loop. (its value is double the length of efss.efss + end_cases.efss)
        """
        self.driver = driver
        self.wait = wait
        if isinstance(end_cases, EndpointFunctionStruct):
            self.end_cases = EFSList(**{"efss": [end_cases]})
        else:
            self.end_cases = end_cases
        self.efss = efss
        if max_non_stop_loop_iter is None:
            self.max_non_stop_loop_iter = ( len(self.efss.efss) * len(self.end_cases.efss) ) * 10
        else:
            self.max_non_stop_loop_iter = max_non_stop_loop_iter
        self.__actual_iter: int = 0
        self.__actual_func_repetitions: int = 0
        self.__actual_func: Callable = None
        self.__exit_loop: bool = False

    def loop(self) -> tuple[webdriver.Chrome, WebDriverWait]:
        """
        Loops through the list of EndpointFunctionStructs and calls the functions until the end case is detected
        """
        self.__exit_loop = False
        while self.__actual_iter < self.max_non_stop_loop_iter and not self.__exit_loop:

            for efs in self.efss.efss:
                print("evaluating endpoint:", efs.regex, "\nfunc:", efs.func.__name__)
                if (re.match(efs.regex, self.driver.current_url) or efs.regex == NO_REGEX):
                    if self.__actual_func == efs.func:
                        self.__actual_func_repetitions += 1
                        if self.__actual_func_repetitions > efs.max_func_repetition:
                            pass
                            # raise InterruptedError(f"Maximum number of repetitions reached for function: {efs.func.__name__}, max repetitions: {efs.max_func_repetition}")
                    else:
                        efs.func(self.driver, self.wait) # In future versions, maybe more params more fexible and dynamic may be added to functions passed
                        print("     executing func:", efs.func.__name__)
                        self.__actual_func = efs.func
                        self.__actual_func_repetitions = 0
                else:
                    self.__actual_iter += 1

                for efs in self.end_cases.efss:
                    if (re.match(efs.regex, self.driver.current_url) or efs.regex == NO_REGEX):#and self.__actual_func != efs.func:
                        print("     executing end case:", efs.func.__name__)
                        if efs.func(self.driver, self.wait):
                            self.__actual_func = efs.func
                            self.__exit_loop = True
                            break
                        else:
                            self.__actual_iter += 1
                    else:
                        self.__actual_iter += 1
                if self.__exit_loop:
                    break
                
        if self.__actual_iter >= self.max_non_stop_loop_iter:
            raise InterruptedError("Maximum number of iterations reached")
        
        return self.driver, self.wait