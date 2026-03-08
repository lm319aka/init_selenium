from pydantic import BaseModel
from typing import Callable, List, Any

# LANGUAGE MANAGER
class Language(BaseModel):
    name: str
    langcode: tuple[str, str]

# ENDPOINT DETECTION
from typing import Callable, Union, Optional
from pydantic import BaseModel

class EndpointFunctionStruct(BaseModel):
    """
    calls the function passed when a certain endpoint is detected using the regex we set

    :param regex: regex to detect
    :param func: function to call
    """
    regex: Union[str, None] = None
    func: Union[Callable[..., Any], None] = None
    max_func_repetition: int = 1

    # class Config:
    #     extra = 'allow'
    #     validate_assignment = True

    # def validate(self):
    #     if self.regex is None and self.func is None:
    #         raise ValueError("At least one of 'regex' or 'func' must be provided")
    #     super().model_validate()

class EFSList(BaseModel):
    """
    List of endpoint function structs (effs abreviated)

    :param efss: list of endpoint function structs
    """
    efss: List[EndpointFunctionStruct]