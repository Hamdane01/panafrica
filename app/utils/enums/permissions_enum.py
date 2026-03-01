from enum import Enum

class PermissionEnum(str, Enum):
    # ignore
    SHOW_ELEMENTS = 'show_elements'
    NOT_ALLOWED = 'not_allowed'
    
    # 1 - Access Conditions
    CREATE_ACCESS_CONDITIONS = 'create_access_conditions'
    READ_ACCESS_CONDITIONS = 'read_access_conditions'
    UPDATE_ACCESS_CONDITIONS = 'update_access_conditions'
    DELETE_ACCESS_CONDITIONS = 'delete_access_conditions'

    CREATE_ACCESS_CONDITION_SA = 'create_access_condition_sa'
    READ_ACCESS_CONDITIONS_SA = 'read_access_conditions_sa'
    UPDATE_ACCESS_CONDITION_SA = 'update_access_condition_sa'
    DELETE_ACCESS_CONDITION_SA = 'delete_access_condition_sa'

    # 2 - Billing
    READ_BILLING_INFO_SA = 'read_billing_info_sa'
    CREATE_USER_BILLING_INFO_SA = 'create_user_billing_info_sa'
    UPDATE_USER_BILLING_INFO_SA = 'update_user_billing_info_sa'
    DELETE_USER_BILLING_INFO_SA = 'delete_user_billing_info_sa'

    # 3 - Certificates
    CREATE_CERTIFICATE = 'create_certificate'
    READ_CERTIFICATE = 'read_certificate'
    READ_CERTIFICATE_SA = 'read_certificate_sa'
    UPDATE_CERTIFICATE = 'update_certificate'
    DELETE_CERTIFICATE = 'delete_certificate'

    # 4 - Cities
    # CREATE_CITY = 'create_city'
    # READ_CITY = 'read_city'
    # UPDATE_CITY = 'update_city'
    # DELETE_CITY = 'delete_city'

    # 5 Contact Messages
    # CREATE_CONTACT_MESSAGE = 'create_contact_message'
    READ_CONTACT_MESSAGE = 'read_contact_message'
    DELETE_CONTACT_MESSAGE = 'delete_contact_message'

    # 6 Countries
    # CREATE_COUNTRY = 'create_country'
    # READ_COUNTRY = 'read_country'
    # UPDATE_COUNTRY = 'update_country'
    # DELETE_COUNTRY = 'delete_country'

    # 7 Currencies
    # CREATE_CURRENCY = 'create_currency'
    # READ_CURRENCY = 'read_currency'
    # UPDATE_CURRENCY = 'update_currency'
    # DELETE_CURRENCY = 'delete_currency'

    # 7 Diploma Types
    CREATE_DIPLOMA_TYPE = 'create_diploma_type'
    READ_DIPLOMA_TYPE = 'read_diploma_type'
    READ_DIPLOMA_TYPE_SA = 'read_diploma_type_sa'
    UPDATE_DIPLOMA_TYPE = 'update_diploma_type'
    DELETE_DIPLOMA_TYPE = 'delete_diploma_type'

    # 8 Documents to Provide
    CREATE_DOCUMENT_TO_PROVIDE = 'create_document_to_provide'
    READ_DOCUMENT_TO_PROVIDE = 'read_document_to_provide'
    UPDATE_DOCUMENT_TO_PROVIDE = 'update_document_to_provide'
    DELETE_DOCUMENT_TO_PROVIDE = 'delete_document_to_provide'
    # UPDATE_STATUS_DOCUMENT_TO_PROVIDE = 'update_status_document_to_provide' # to delete

    # 9 Student documents
    # READ_STUDENT_DOCUMENTS = 'read_student_documents' # to delete
    # VALIDATE_STUDENT_DOCUMENTS = 'validate_student_documents' # to delete

    # 10 Domains
    CREATE_DOMAIN = 'create_domain'
    READ_DOMAIN = 'read_domain'
    UPDATE_DOMAIN = 'update_domain'
    DELETE_DOMAIN = 'delete_domain'

    # 11 Education Levels 
    # CREATE_EDUCATION_LEVEL = 'create_education_level'
    # READ_EDUCATION_LEVEL = 'read_education_level'
    # UPDATE_EDUCATION_LEVEL = 'update_education_level'
    # DELETE_EDUCATION_LEVEL = 'delete_education_level'

    # 12 Fees
    CREATE_FEE = 'create_new_fee'
    READ_FEES = 'read_fees'
    UPDATE_FEE = 'update_fee'
    DELETE_FEE = 'delete_fee'

    # 13 Filiere School Sites
    READ_FILIERE_SCHOOL_SITE = 'read_filiere_school_site'
    READ_FILIERE_SCHOOL_SITE_SA = 'read_filiere_school_site_sa'
    DELETE_FILIERE_SCHOOL_SITE_SA = 'delete_filiere_school_site_sa'
    UPDATE_FILIERE_SCHOOL_SITE_SA = 'update_filiere_school_site_sa'
    IMPORT_FILIERE_SCHOOL_SITES = 'import_filiere_school_sites'
    IMPORT_FILIERE_SCHOOL_SITES_SA = 'import_filiere_school_sites_sa'
    ASSIGNMENT_FILIERE_TO_SCHOOL_SITES_SA = 'assignment_filiere_to_school_sites_sa'
    ASSIGNMENT_FILIERE_SCHOOL_SITES_TO_ACCESS_CONDITIONS_SA = 'assignment_filiere_school_sites_to_access_conditions_sa'
    #CREATE_FILIERE_SCHOOL_SITE = 'create_filiere_school_site'
    #ASSIGNMENT_FILIERE_TO_SCHOOL_SITES = 'assignment_filiere_to_school_sites'
    #DELETE_FILIERE_SCHOOL_SITE = 'delete_filiere_school_site'
    #UPDATE_FILIERE_SCHOOL_SITE = 'update_filiere_school_site'
    #ASSIGNMENT_FILIERE_SCHOOL_SITES_TO_ACCESS_CONDITIONS = 'assignment_filiere_school_sites_to_access_conditions'

    # 14 Filieres
    CREATE_FILIERE = 'create_filiere'
    READ_FILIERE = 'read_filiere'
    UPDATE_FILIERE = 'update_filiere'
    DELETE_FILIERE = 'delete_filiere'

    # 15 Galleries
    CREATE_NEW_GALLERY = 'create_new_gallery'
    READ_GALLERY = 'read_gallery'
    UPDATE_GALLERY = 'update_gallery'
    DELETE_GALLERY = 'delete_gallery'

    # 16 Interviews
    # CREATE_INTERVIEW = 'create_interview'
    # READ_INTERVIEW = 'read_interview'
    # READ_STUDENT_INTERVIEW = 'read_student_interview'
    # COMPLETE_INTERVIEW = 'complete_interview'
    # SCHEDULE_INTERVIEW = 'schedule_interview'
    # DELETE_PENDING_INTERVIEW = 'delete_pending_interview'

    # 17 Motifs
    CREATE_MOTIF = 'create_motif'
    READ_MOTIF = 'read_motif'
    UPDATE_MOTIF = 'update_motif'
    DELETE_MOTIF = 'delete_motif'

    # 18 Nationalities
    # CREATE_NATIONALITY = 'create_nationality'
    # READ_NATIONALITY = 'read_nationality'
    # UPDATE_NATIONALITY = 'update_nationality'
    # DELETE_NATIONALITY = 'delete_nationality'

    # 19 Notification Settings
    READ_NOTIFICATION_SETTING = 'read_notification_setting'
    UPDATE_NOTIFICATION_SETTING = 'update_notification_setting'
    READ_USER_NOTIFICATION_SETTING = 'read_user_notification_setting'
    UPDATE_USER_NOTIFICATION_SETTING = 'update_user_notification_setting'
    
    # 20 Notifications
    SEND_NOTIFICATION = 'send_notification'
    READ_USER_NOTIFICATION = 'read_user_notification'
    READ_USER_NOTIFICATION_SA = 'read_user_notification_sa'
    READ_NOTIFICATION = 'read_notification'
    DELETE_NOTIFICATION = 'delete_notification'
    
    # 21 Payments
    CREATE_PAYMENT = 'create_new_payment'
    #CREATE_CHECKOUT_SESSION = 'create_checkout_session'
    #VERIFY_PAYMENT = 'verify_payment'
    READ_PAYMENT = 'read_payment'
    CANCEL_PAYMENT = 'cancel_payment'

    # 22 Permissions
    #PERMISSIONS_CATEGORY = 'permissions_category'

    # 23 Requests
    CREATE_REQUEST = 'create_request'
    CREATE_REQUEST_SA = 'create_request_sa'
    CREATE_REQUEST_BY_STUDENT = 'create_request_by_student'
    UPLOAD_FILE = 'upload_file'
    READ_REQUEST = 'read_request'
    READ_REQUEST_SA = 'read_request_sa'
    UPDATE_REQUEST = 'update_request'
    UPDATE_REQUEST_STATUS = 'update_request_status'
    ASSIGN_REQUEST = 'assign_request'
    #READ_STUDENT_REQUEST = 'read_student_request'
    DELETE_REQUEST = 'delete_request'
    DELETE_REQUEST_SA = 'delete_request_sa'
    VALIDATE_REQUEST = 'validate_request'

    # 24 Roles
    CREATE_ROLE = 'create_role'
    READ_ROLE = 'read_role'
    UPDATE_ROLE = 'update_role'
    DELETE_ROLE = 'delete_role'
    # ACTIVATE_ROLE = 'activate_role'
    # MIGRATE_USERS_ROLE = 'migrate_users_role'

    # 25 School Admin Registration Requests
    READ_SCHOOL_ADMIN_REGISTRATION_REQUEST = 'read_request_school_admin'
    UPDATE_SCHOOL_ADMIN_REGISTRATION_REQUEST = 'update_request_school_admin'
    DELETE_SCHOOL_ADMIN_REGISTRATION_REQUEST = 'delete_request_school_admin'
    

    # 26 School Sites
    CREATE_SCHOOL_SITE_SA = 'create_school_site_sa'
    READ_SCHOOL_SITES_SA = 'read_school_sites_sa'
    UPDATE_SCHOOL_SITE_SA = 'update_school_site_sa'
    DELETE_SCHOOL_SITE_SA = 'delete_school_site_sa'
    
    READ_SCHOOL_SITES = 'read_school_sites'
    UPDATE_SCHOOL_SITE = 'update_school_site'
    DELETE_SCHOOL_SITE = 'delete_school_site'
    ASSIGN_SCHOOL_SITE_TRAINING_LEVELS = 'assign_school_site_training_levels'
    # UPLOAD_LOGO = 'upload_logo'
    # UPLOAD_SIGNATURE = 'upload_signature'

    # 27 Schools
    CREATE_SCHOOL = 'create_school'
    READ_SCHOOL = 'read_school'
    UPDATE_SCHOOL = 'update_school'
    DELETE_SCHOOL = 'delete_school'
    READ_SCHOOL_SA = 'read_school_sa'
    IMPORT_SCHOOLS_AND_FILIERES= 'import_schools_and_filieres'

    # 28 Sessions
    CREATE_SESSION = 'create_session'
    READ_SESSION = 'read_session'
    DELETE_SESSION = 'delete_session'
    UPDATE_SESSION = 'update_session'

    # 29 Settings
    CREATE_SETTING = 'create_setting'
    READ_SETTING = 'read_setting'
    UPDATE_SETTING = 'update_setting'

    # 30 Statistics
    # READ_STATISTIC = 'read_statistic'

    # 31 Student Certificates
    CREATE_STUDENT_CERTIFICATE = 'create_student_certificate'
    READ_STUDENT_CERTIFICATE = 'read_student_certificate'
    DELETE_STUDENT_CERTIFICATE = 'delete_student_certificate'
    #GENERATE_CERTIFICATE = 'generate_certificate'
    READ_STUDENT_CERTIFICATE_SA = 'read_student_certificate_sa'
    DELETE_STUDENT_CERTIFICATE_SA = 'delete_student_certificate_sa'


    # 32 Student Documents Provided
    ADMIN_UPLOAD_STUDENT_DOCUMENT = 'admin_upload_student_document'
    CREATE_STUDENT_DOCUMENT_PROVIDED = 'create_student_document_provided'
    UPDATE_STUDENT_DOCUMENT_PROVIDED = 'update_student_document_provided'
    REJECTION_STUDENT_DOCUMENT = 'rejection_student_document'
    REJECTION_STUDENT_DOCUMENT_SA = 'rejection_student_document_sa'
    READ_STUDENT_DOCUMENT_PROVIDED = 'read_student_document_provided'
    READ_STUDENT_DOCUMENT_PROVIDED_SA = 'read_student_document_provided_sa'
    DELETE_STUDENT_DOCUMENT_PROVIDED = 'delete_student_document_provided'
    DELETE_STUDENT_DOCUMENT_PROVIDED_SA = 'delete_student_document_provided_sa'
    
    # 33 Student Education Levels
    CREATE_STUDENT_EDUCATION_LEVEL = 'create_student_education_level'
    UPDATE_STUDENT_EDUCATION_LEVEL = 'update_student_education_level'
    DELETE_STUDENT_EDUCATION_LEVEL = 'delete_student_education_level'
    READ_STUDENT_EDUCATION_LEVEL = 'read_student_education_level'
    READ_STUDENT_EDUCATION_LEVEL_SA = 'read_student_education_level_sa'

    # 34 Student Filieres
    READ_STUDENT_FILIERE = 'read_student_filiere'
    READ_STUDENT_FILIERE_SA = 'read_student_filiere_sa'
    DELETE_STUDENT_FILIERE = 'delete_student_filiere'
    UPDATE_STUDENT_FILIERE = 'update_student_filiere'
    UPDATE_STUDENT_FILIERE_SA = 'update_student_filiere_sa'
    READ_STUDENT_FILIERE_DETAIL = 'read_student_filiere_detail'
    READ_STUDENT_FILIERE_DETAIL_SA = 'read_student_filiere_detail_sa'
    READ_STUDENT_FILIERE_SO = 'read_student_filiere_so'
    READ_STUDENT_FILIERE_DETAIL_SO = 'read_student_filiere_detail_so'
    READ_STUDENT_FILIERE_M = 'read_student_filiere_m'
    READ_STUDENT_FILIERE_DETAIL_M = 'read_student_filiere_detail_m'
    READ_STUDENT_FILIERE_E = 'read_student_filiere_e'
    READ_STUDENT_FILIERE_DETAIL_E = 'read_student_filiere_detail_e'

    # 35 Students
    CREATE_STUDENT = 'create_student'
    READ_STUDENT = 'read_student'
    READ_STUDENT_SA = 'read_student_sa'
    READ_STUDENT_SO = 'read_student_so'
    READ_STUDENT_M = 'read_student_m'
    READ_STUDENT_E = 'read_student_e'
    READ_REGISTRERED_STUDENT = 'read_registered_student',
    READ_REGISTRERED_STUDENT_SA = 'read_registered_student_sa',
    UPDATE_STUDENT = 'update_student'
    # CHANGE_PASSWORD_STUDENT = 'change_password_student'
    DELETE_STUDENT = 'delete_student'
    DELETE_STUDENT_SA = 'delete_student_sa'

    # 36 Training Levels
    CREATE_TRAINING_LEVEL = 'create_training_level'
    READ_TRAINING_LEVEL = 'read_training_level'
    UPDATE_TRAINING_LEVEL = 'update_training_level'
    DELETE_TRAINING_LEVEL = 'delete_training_level'

    # 37 Users
    
    READ_USERS = 'read_users'
          
    CREATE_ADMIN_USER = 'create_admin_user'
    UPDATE_ADMIN_USER = 'update_admin_user'
    READ_ADMIN_USERS = 'read_admin_users'
    DELETE_ADMIN_USER = 'delete_admin_user'
    
    CREATE_AGENT_USER = 'create_agent_user'
    READ_AGENT_USERS = 'read_agent_users'
    UPDATE_AGENT_USER = 'update_agent_user'
    DELETE_AGENT_USER = 'delete_agent_user'
    
    CREATE_SCHOLARSHIP_ORGANIZATION_USER = 'create_scholarship_organization_user',
    READ_SCHOLARSHIP_ORGANIZATION_USERS = 'read_scholarship_organization_users',
    UPDATE_SCHOLARSHIP_ORGANIZATION_USER = 'update_scholarship_organization_user',
    DELETE_SCHOLARSHIP_ORGANIZATION_USER = 'delete_scholarship_organization_user',

    CREATE_MINISTRY_USER = 'create_ministry_user',
    READ_MINISTRY_USERS = 'read_ministry_users',
    UPDATE_MINISTRY_USER = 'update_ministry_user',
    DELETE_MINISTRY_USER = 'delete_ministry_user',

    CREATE_EMBASSY_USER = 'create_embassy_user',
    READ_EMBASSY_USERS = 'read_embassy_users',
    UPDATE_EMBASSY_USER = 'update_embassy_user',
    DELETE_EMBASSY_USER = 'delete_embassy_user',
    
    CREATE_SCHOOL_USER = 'create_school_user'
    READ_SCHOOL_USERS = 'read_school_users'
    UPDATE_SCHOOL_USER = 'update_school_user'
    DELETE_SCHOOL_USER = 'delete_school_user'
    
    CHANGE_USER_PASSWORD = 'change_user_password'

    # 38 Website Images
    #CREATE_NEW_WEBSITE_IMAGE = 'create_new_website_image'
    READ_WEBSITE_IMAGES = 'read_website_images'
    UPDATE_WEBSITE_IMAGE = 'update_website_image'
    DELETE_WEBSITE_IMAGE = 'delete_website_image'
    #DOWNLOAD_WEBSITE_IMAGE = 'download_website_image'

    # 40 Applications
    # READ_APPLICATION = 'read_application'
    # READ_APPLICATION_SA = 'read_application_sa'
    
    # 41 Ratings
    READ_RATING_SA = 'read_rating_sa'
    READ_RATING = 'read_rating'
    ACTIVATE_RATING = 'activate_rating'
    DELETE_RATING = 'delete_rating'

     
    # 42 Template Lettres
    CREATE_TEMPLATE_LETTER = 'create_template_letter'
    READ_TEMPLATE_LETTER = 'read_template_letter'
    UPDATE_TEMPLATE_LETTER = 'update_template_letter'
    DELETE_TEMPLATE_LETTER = 'delete_template_letter'
    
    # 43 Default Template Lettres 
    CREATE_DEFAULT_TEMPLATE_LETTER = 'create_default_template_letter'
    READ_DEFAULT_TEMPLATE_LETTER = 'read_default_template_letter'
    UPDATE_DEFAULT_TEMPLATE_LETTER = 'update_default_template_letter'
    DELETE_DEFAULT_TEMPLATE_LETTER = 'delete_default_template_letter'
    
    # 44 Information Requests
    CREATE_INFORMATION_REQUEST_SA = 'create_information_request_sa'
    READ_INFORMATION_REQUEST_SA = 'read_information_request_sa'
    UPDATE_INFORMATION_REQUEST_SA = 'update_information_request_sa'
    DELETE_INFORMATION_REQUEST_SA = 'delete_information_request_sa'
    UPDATE_INFORMATION_REQUEST_STATUS_SA = 'update_information_request_status_sa'
    
    # 45 Update Legal Document
    UPDATE_TERMS_CONDITIONS = 'update_terms_conditions'
    UPDATE_PRIVACY_POLICY= 'update_privacy_policy'
    
    # ==================== REVIEWS PERMISSIONS ====================
    
    # Lecture des avis
    READ_REVIEW = 'read_review'
    READ_REVIEW_STATISTICS = 'read_review_statistics'
    
    # Modification des avis
    UPDATE_REVIEW = 'update_review'
    DELETE_REVIEW = 'delete_review'
    
    # Modération des avis
    MODERATE_REVIEW = 'moderate_review'
    
    # Gestion des fonctionnalités des avis
    MANAGE_REVIEW_FEATURES = 'manage_review_features'
 
    
