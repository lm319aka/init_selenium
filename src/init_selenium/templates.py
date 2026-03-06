from pydantic import BaseModel
from typing import Callable, List, Any

# LANGUAGE MANAGER
class Language(BaseModel):
    name: str
    langcode: tuple[str, str]

# ENDPOINT DETECTION
class EndpointFunctionStruct(BaseModel):
    """
    calls the function passed when a certain endpoint is detected using the regex we set

    :param regex: regex to detect
    :param func: function to call
    """
    regex: str | None
    func: Callable[..., Any] | None
    max_func_repetition: int = 1

class EFSList(BaseModel):
    """
    List of endpoint function structs (effs abreviated)

    :param efss: list of endpoint function structs
    """
    efss: List[EndpointFunctionStruct]