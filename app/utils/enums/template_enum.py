import enum

class TemplateEnum(enum.Enum):
    # Étudiant
    CONFIRMATION_REGISTRATION_STUDENT = "confirmation_registration_student"
    WELCOME_REGISTRATION_STUDENT = "welcome_registration_student"
    RESET_PASS_STUDENT = "reset_pass_student"
    PASS_RESET_SUCCESS_STUDENT = "pass_reset_success_student"
    # Admin école
    REQUEST_CREATED_SCHOOL_ADMIN = "request_created_school_admin"
    RESET_PASS_SCHOOL_ADMIN = "reset_pass_school_admin"
    WELCOME_REGISTRATION_SCHOOL_ADMIN = "welcome_registration_school_admin"
    ACCOUNT_ACCESS_SCHOOL_ADMIN = "account_access_school_admin"
 
    # document provided
    REJECT_DOCUMENT_STUDENT = "reject_document_student"
    ACCEPT_DOCUMENT_STUDENT = "accept_document_student"