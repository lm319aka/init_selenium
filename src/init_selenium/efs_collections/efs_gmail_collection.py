from init_selenium.efs_collections.efs_collection_std import EFSCollection
from init_selenium.templates import EndpointFunctionStruct
from init_selenium.const import NO_REGEX


class EFSGmailCollection(EFSCollection):
    
    def __init__(self, driver, wait, **kwargs):

        super().__init__(driver, wait, **kwargs)

        self.efs_type_email = EndpointFunctionStruct(
            regex=NO_REGEX, # r"^*https://accounts.google.com/v3/signin.*"
            func=self.funcs["type_email"]
        )
        self.efs_type_password = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["type_password"]
        )
        self.efs_type_phone = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["type_phone"]
        )
        self.efs_check_if_2steps_verif_suggested = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["check_if_2steps_verif_suggested"]
        )
        self.efs_check_if_recovery_options_suggested = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["check_if_recovery_options_suggested"]
        )
        self.efs_check_if_home_address_suggested = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["check_if_home_address_suggested"]
        )
        self.efs_check_if_too_many_attempts = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["check_if_too_many_attempts"]
        )
        self.efs_check_if_verification_code = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["check_if_verification_code"]
        )
        self.efs_check_if_capcha = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["check_if_capcha"]
        )
        self.efs_not_saving_info = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["not_saving_info"]
        )
        self.efs_not_following_suggestions = EndpointFunctionStruct(
            regex=NO_REGEX,
            func=self.funcs["not_following_suggestions"]
        )

    

class EFSGmailEndCasesCollection(EFSCollection):
    
    def __init__(self, driver, wait, **kwargs):
        
        super().__init__(driver, wait, **kwargs)

        self.efs_check_if_mail_inbox = EndpointFunctionStruct(
            regex=r"^https://mail.google.com/mail/u/0/#inbox$",
            func=self.funcs["check_if_mail_inbox"]
        )
