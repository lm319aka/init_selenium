import re
import time
import logging
from typing import Callable, Optional, Tuple
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from init_selenium.templates import EndpointFunctionStruct, EFSList
from init_selenium.const import NO_REGEX

logger = logging.getLogger(__name__)

class EndpointFunctionCaller:
    def __init__(self, 
                 driver: webdriver.Chrome, 
                 wait: WebDriverWait,
                 end_cases: EFSList,
                 efss: EFSList,
                 max_non_stop_loop_iter: Optional[int] = None):
        self.driver = driver
        self.wait = wait
        self.end_cases = end_cases
        self.efss = efss
        
        # Heuristic for max iterations if not provided
        if max_non_stop_loop_iter is None:
            self.max_non_stop_loop_iter = (len(self.efss.efss) + len(self.end_cases.efss)) * 5
        else:
            self.max_non_stop_loop_iter = max_non_stop_loop_iter
            
        self._last_func: Optional[Callable] = None
        self._func_repetitions = 0

    def _should_execute(self, efs: EndpointFunctionStruct) -> bool:
        """Determines if a function should be executed based on URL regex or NO_REGEX."""
        if efs.regex == NO_REGEX:
            return True
        return bool(re.match(efs.regex, self.driver.current_url))

    def loop(self) -> Tuple[webdriver.Chrome, WebDriverWait]:
        """
        Main execution loop. It iterates through available functions and 
        exit conditions until an end case returns True or max iterations are reached.
        """
        actual_iter = 0
        
        while actual_iter < self.max_non_stop_loop_iter:
            # 1. Check End Cases first (Priority)
            for efs in self.end_cases.efss:
                if self._should_execute(efs):
                    logger.debug(f"Evaluating end case: {efs.func.__name__}")
                    if efs.func(self.driver, self.wait):
                        logger.info(f"End case reached: {efs.func.__name__}")
                        return self.driver, self.wait

            # 2. Check regular EFS
            executed_any = False
            for efs in self.efss.efss:
                if self._should_execute(efs):
                    # Prevent infinite loops of the same function if it doesn't change state
                    if self._last_func == efs.func:
                        self._func_repetitions += 1
                        if self._func_repetitions >= efs.max_func_repetition:
                            continue 
                    else:
                        self._last_func = efs.func
                        self._func_repetitions = 0

                    logger.info(f"Executing: {efs.func.__name__}")
                    efs.func(self.driver, self.wait)
                    executed_any = True
                    break # Execute one action per iteration to allow state to refresh

            if not executed_any:
                actual_iter += 1
                time.sleep(1) # Small sleep to avoid CPU pinning if no state is detected
            else:
                actual_iter = 0 # Reset iteration counter on successful action

        raise TimeoutError("Maximum iterations reached without hitting an end case.")
