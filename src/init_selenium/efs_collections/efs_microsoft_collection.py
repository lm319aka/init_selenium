from init_selenium.efs_collections.efs_collection_std import EFSCollection
from init_selenium.templates import EndpointFunctionStruct
from init_selenium.const import NO_REGEX


class EFSMicrosoftCollection(EFSCollection):
    
    def __init__(self, driver, wait, **kwargs):

        super().__init__(driver, wait, **kwargs)

        self.efs_type_email = EndpointFunctionStruct(
            regex=r"^https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
            func=self.funcs["type_email"]
        )
        self.efs_verif_with_other_mail = EndpointFunctionStruct(
            regex=r"^https://login.live.com/oauth20_authorize.srf",
            func=self.funcs["verif_with_other_mail"]
        )
        self.efs_type_password = EndpointFunctionStruct(
            regex=r"^(https://login.live.com/oauth20_authorize.srf|other_regex)",
            func=self.funcs["type_password"]
        )

        self.efs_passkey_creation_interrupted = EndpointFunctionStruct(
            regex=r"^https://account.live.com/interrupt/passkey/enroll",
            func=self.funcs["passkey_creation_interrupted"]
        )
        self.efs_mantain_session = EndpointFunctionStruct(
            regex=r"^https://login.live.com/ppsecure/post.srf",
            func=self.funcs["mantain_session"]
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

    

class EFSMicrosoftEndCasesCollection(EFSCollection):
    
    def __init__(self, driver, wait, **kwargs):
        
        super().__init__(driver, wait, **kwargs)

        self.efs_check_if_outlook_inbox = EndpointFunctionStruct(
            regex=r"^https://account.microsoft.com",
            func=self.funcs["check_if_outlook_inbox"]
        )

        self.efs_try_later_error = EndpointFunctionStruct(
            regex=r"^https://login.live.com/oauth20_authorize.srf",
            func=self.funcs["try_later_error"]
        )
