from sqlalchemy.orm import Session
from app.models.v1.permission import Permission
from app.models.v1.permissions_category import PermissionsCategoryEnum

def seed_permissions(db: Session):
    """Seed permissions for roles, users, and other active permission groups.
    
    Note:
      - For each permission pair (e.g. READ_DIPLOMA_TYPE and READ_DIPLOMA_TYPE_SA),
        the ones ending with _SA use category_permission_id = SCHOOL_ADMIN,
        while the others use category_permission_id = TLS_ADMIN.
    """
    
    permissions_data = [
        # ==================== ROLES PERMISSIONS ====================
        {
            "id": "create_role",
            "name": "Create Role",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "roles_manager",
            "description": "Allows creation of new roles with custom permission sets."
        },
        {
            "id": "read_role",
            "name": "View Roles",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "roles_manager",
            "description": "Permits viewing of all system roles and their configurations."
        },
        {
            "id": "update_role",
            "name": "Update Role",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "roles_manager",
            "description": "Enables modification of existing role permissions and settings."
        },
        {
            "id": "delete_role",
            "name": "Delete Role",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "roles_manager",
            "description": "Authorizes removal of roles from the system."
        },
        # {
        #     "id": "activate_role",
        #     "name": "Activate/Deactivate Role",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "roles_manager",
        #     "description": "Controls activation status of roles in the system."
        # },
        # {
        #     "id": "migrate_users_role",
        #     "name": "Migrate Users Between Roles",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "roles_manager",
        #     "description": "Allows bulk transfer of users from one role to another."
        # },

        # ==================== USERS PERMISSIONS ====================
        
        {
            "id": "read_users",
            "name": "View Users",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Grants access to view user accounts."
        },
        {
            "id": "create_user",
            "name": "Create User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Authorizes creation of new user accounts in the system."
        },
        {
            "id": "update_user",
            "name": "Update User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits editing of user profiles and basic information."
        },
        {
            "id": "create_admin_user",
            "name": "Create Agent User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Allows creation of Admin-type user accounts."
        },
        {
            "id": "update_admin_user",
            "name": "Update Admin User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits editing of Admin user profiles and basic information."
        },
        {
            "id": "delete_admin_user",
            "name": "Delete Admin User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits deletion of Admin user accounts."
        },
        {
            "id": "read_admin_users",
            "name": "View Admin Users",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Grants access to view administrator user accounts."
        },
        {
            "id": "create_agent_user",
            "name": "Create Agent User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Allows creation of agent-type user accounts."
        },
        {
            "id": "update_agent_user",
            "name": "Update Agent User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits editing of agent user profiles and basic information."
        },
        {
            "id": "delete_agent_user",
            "name": "Delete Agent User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits deletion of agent user accounts."
        },
        {
            "id": "read_agent_users",
            "name": "View Agent Users",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits viewing of all agent user accounts."
        },
        {
            "id": "create_scholarship_organization_user",
            "name": "Create Scholarship Organization User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Allows creation of Scholarship Organizationtype user accounts."
        },
        {
            "id": "update_scholarship_organization_user",
            "name": "Update Scholarship Organization User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits editing of Scholarship Organization user profiles and basic information."
        },
        {
            "id": "delete_scholarship_organization_user",
            "name": "Delete Scholarship Organization User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits deletion of Scholarship Organization user accounts."
        },
        {
            "id": "read_scholarship_organization_users",
            "name": "View Scholarship Organization Users",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits viewing of all Scholarship Organization user accounts."
        },
        {
            "id": "create_ministry_user",
            "name": "Create Ministry User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Allows creation of Ministry type user accounts."
        },
        {
            "id": "update_ministry_user",
            "name": "Update Ministry User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits editing of Ministry user profiles and basic information."
        },
        {
            "id": "delete_ministry_user",
            "name": "Delete Ministry User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits deletion of Ministry user accounts."
        },
        {
            "id": "read_ministry_users",
            "name": "View Ministry Users",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits viewing of all Ministry user accounts."
        },
        {
            "id": "create_embassy_user",
            "name": "Create Embassy User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Allows creation of Embassy type user accounts."
        },
        {
            "id": "update_embassy_user",
            "name": "Update Embassy User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits editing of Embassy user profiles and basic information."
        },
        {
            "id": "delete_embassy_user",
            "name": "Delete Embassy User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits deletion of Embassy user accounts."
        },
        {
            "id": "read_embassy_users",
            "name": "View Embassy Users",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits viewing of all Embassy user accounts."
        },
        {
            "id": "create_school_user",
            "name": "Create School User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Authorizes creation of school administrator accounts."
        },
        {
            "id": "read_school_users",
            "name": "View School Users",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Grants access to view school administrator accounts."
        },
        {
            "id": "update_school_user",
            "name": "Update School User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits editing of school administrator profiles and basic information."
        },
        {
            "id": "delete_school_user",
            "name": "Delete School User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits deletion of school administrator accounts."
        },      
        {
            "id": "change_user_password",
            "name": "Change User Password",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Allows administrators to reset user passwords."
        },
        {
            "id": "deactivate_user",
            "name": "Deactivate User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Permits temporary deactivation of user accounts."
        },
        {
            "id": "delete_user",
            "name": "Delete User",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "users_manager",
            "description": "Authorizes permanent deletion of user accounts."
        },

        # ==================== ACCESS CONDITIONS ====================
        {
            "id": "create_access_conditions",
            "name": "Create Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows creation of access conditions."
        },
        {
            "id": "read_access_conditions",
            "name": "View Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows viewing of access conditions."
        },
        {
            "id": "update_access_conditions",
            "name": "Update Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows updating access conditions."
        },
        {
            "id": "delete_access_conditions",
            "name": "Delete Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows deletion of access conditions."
        },
        {
            "id": "create_access_condition_sa",
            "name": "Create Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows creation of access conditions."
        },
        {
            "id": "read_access_conditions_sa",
            "name": "View Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows viewing of access conditions."
        },
        {
            "id": "update_access_condition_sa",
            "name": "Update Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows updating access conditions."
        },
        {
            "id": "delete_access_condition_sa",
            "name": "Delete Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "access_conditions_manager",
            "description": "Allows deletion of access conditions."
        },

        # ==================== BILLING ====================
        {
            "id": "read_billing_info_sa",
            "name": "View Billing Information",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "billing_manager",
            "description": "Allows viewing billing information."
        },
        {
            "id": "create_user_billing_info_sa",
            "name": "Create User Billing Information",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "billing_manager",
            "description": "Allows creation of billing information for users."
        },
        {
            "id": "update_user_billing_info_sa",
            "name": "Update User Billing Information",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "billing_manager",
            "description": "Allows updating of user billing information."
        },
        {
            "id": "delete_user_billing_info_sa",
            "name": "Delete User Billing Information",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "billing_manager",
            "description": "Allows deletion of user billing information."
        },

        # ==================== CERTIFICATES ====================
        {
            "id": "create_certificate",
            "name": "Create Certificate",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "certificates_manager",
            "description": "Allows creation of certificates."
        },
        {
            "id": "read_certificate",
            "name": "View Certificate",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "certificates_manager",
            "description": "Allows viewing of certificates."
        },
        {
            "id": "update_certificate",
            "name": "Update Certificate",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "certificates_manager",
            "description": "Allows updating certificates."
        },
        {
            "id": "delete_certificate",
            "name": "Delete Certificate",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "certificates_manager",
            "description": "Allows deletion of certificates."
        },
        {
            "id": "read_certificate_sa",
            "name": "View Certificate",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "certificates_manager",
            "description": "Allows viewing of certificates."
        },

        # ==================== CONTACT MESSAGES ====================
        {
            "id": "read_contact_message",
            "name": "View Contact Message",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "contact_messages_manager",
            "description": "Allows viewing of contact messages."
        },
        {
            "id": "delete_contact_message",
            "name": "Delete Contact Message",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "contact_messages_manager",
            "description": "Allows deletion of contact messages."
        },

        # ==================== DIPLOMA TYPES ====================
        {
            "id": "create_diploma_type",
            "name": "Create Diploma Type",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "diploma_types_manager",
            "description": "Allows creation of diploma types."
        },
        {
            "id": "read_diploma_type",
            "name": "View Diploma Type",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "diploma_types_manager",
            "description": "Allows viewing of diploma types."
        },
        {
            "id": "update_diploma_type",
            "name": "Update Diploma Type",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "diploma_types_manager",
            "description": "Allows updating diploma types."
        },
        {
            "id": "delete_diploma_type",
            "name": "Delete Diploma Type",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "diploma_types_manager",
            "description": "Allows deletion of diploma types."
        },
        {
            "id": "read_diploma_type_sa",
            "name": "View Diploma Type",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "diploma_types_manager",
            "description": "Allows viewing of diploma types."
        },

        # ==================== DOCUMENTS TO PROVIDE ====================

        {
            "id": "create_document_to_provide",
            "name": "Create Document to Provide",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "documents_to_provide_manager",
            "description": "Allows creation of documents required for application procedures."
        },
        {
            "id": "read_document_to_provide",
            "name": "View Document to Provide",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "documents_to_provide_manager",
            "description": "Allows viewing of documents required for application procedures."
        },
        {
            "id": "update_document_to_provide",
            "name": "Update Document to Provide",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "documents_to_provide_manager",
            "description": "Allows updating documents required for application procedures."
        },
        {
            "id": "delete_document_to_provide",
            "name": "Delete Document to Provide",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "documents_to_provide_manager",
            "description": "Allows deletion of documents required for application procedures."
        },
        {
            "id": "update_status_document_to_provide",
            "name": "Update Status of Document to Provide",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "documents_to_provide_manager",
            "description": "Allows updating the status of documents required for application procedures."
        },

        # ==================== STUDENT DOCUMENTS ====================
        # {
        #     "id": "read_student_documents",
        #     "name": "View Student Documents",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "student_documents_manager",
        #     "description": "Allows viewing of student documents."
        # },
        # {
        #     "id": "validate_student_documents",
        #     "name": "Validate Student Documents",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "student_documents_manager",
        #     "description": "Allows validation of student documents."
        # },

        # ==================== DOMAINS ====================
        {
            "id": "create_domain",
            "name": "Create Domain",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "domains_manager",
            "description": "Allows creation of domain-related information."
        },
        {
            "id": "read_domain",
            "name": "View Domain",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "domains_manager",
            "description": "Allows viewing of domain-related information."
        },
        {
            "id": "update_domain",
            "name": "Update Domain",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "domains_manager",
            "description": "Allows updating domain-related information."
        },
        {
            "id": "delete_domain",
            "name": "Delete Domain",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "domains_manager",
            "description": "Allows deletion of domain-related information."
        },

        # ==================== EDUCATION LEVELS ====================
        # {
        #     "id": "create_education_level",
        #     "name": "Create Education Level",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "education_levels_manager",
        #     "description": "Allows creation of education levels."
        # },
        # {
        #     "id": "read_education_level",
        #     "name": "View Education Level",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "education_levels_manager",
        #     "description": "Allows viewing of education levels."
        # },
        # {
        #     "id": "update_education_level",
        #     "name": "Update Education Level",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "education_levels_manager",
        #     "description": "Allows updating education levels."
        # },
        # {
        #     "id": "delete_education_level",
        #     "name": "Delete Education Level",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "education_levels_manager",
        #     "description": "Allows deletion of education levels."
        # },

        # ==================== FEES ====================
        {
            "id": "create_new_fee",
            "name": "Create Fee",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "fees_manager",
            "description": "Allows creation of new fees."
        },
        {
            "id": "read_fees",
            "name": "View Fees",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "fees_manager",
            "description": "Allows viewing of fees."
        },
        {
            "id": "update_fee",
            "name": "Update Fee",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "fees_manager",
            "description": "Allows updating fees."
        },
        {
            "id": "delete_fee",
            "name": "Delete Fee",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "fees_manager",
            "description": "Allows deletion of fees."
        },

        # ==================== FILIERE SCHOOL SITES ====================
        {
            "id": "read_filiere_school_site",
            "name": "View Filiere School Site",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows viewing of filiere school site associations."
        },
        {
            "id": "update_filiere_school_site_sa",
            "name": "Update Filiere School Site",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows updating of filiere school site associations."
        },
        {
            "id": "read_filiere_school_site_sa",
            "name": "View Filiere School Site",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows viewing of filiere school site associations."
        },
        {
            "id": "delete_filiere_school_site_sa",
            "name": "Delete Filiere School Site",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows deletion of filiere school site associations."
        },
        {
            "id": "import_filiere_school_sites",
            "name": "Import Filiere School Sites",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows import of filiere school sites."
        },
        {
            "id": "import_filiere_school_sites_sa",
            "name": "Import Filiere School Sites",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows import of filiere school sites."
        },
        {
            "id": "assignment_filiere_to_school_sites_sa",
            "name": "Assign Filiere to School Sites",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows assignment of filieres to school sites."
        },
        {
            "id": "assignment_filiere_school_sites_to_access_conditions_sa",
            "name": "Assign School Sites to Access Conditions",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "filiere_school_sites_manager",
            "description": "Allows assignment of filiere school sites to access conditions."
        },

        # ==================== FILIERES ====================
        {
            "id": "create_filiere",
            "name": "Create Filiere",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "filieres_manager",
            "description": "Allows creation of filieres."
        },
        {
            "id": "read_filiere",
            "name": "View Filiere",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "filieres_manager",
            "description": "Allows viewing of filieres."
        },
        {
            "id": "update_filiere",
            "name": "Update Filiere",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "filieres_manager",
            "description": "Allows updating filieres."
        },
        {
            "id": "delete_filiere",
            "name": "Delete Filiere",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "filieres_manager",
            "description": "Allows deletion of filieres."
        },

        # ==================== GALLERIES ====================
        {
            "id": "create_new_gallery",
            "name": "Create Gallery",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "galleries_manager",
            "description": "Allows creation of new galleries."
        },
        {
            "id": "read_gallery",
            "name": "View Gallery",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "galleries_manager",
            "description": "Allows viewing of galleries."
        },
        {
            "id": "update_gallery",
            "name": "Update Gallery",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "galleries_manager",
            "description": "Allows updating galleries."
        },
        {
            "id": "delete_gallery",
            "name": "Delete Gallery",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "galleries_manager",
            "description": "Allows deletion of galleries."
        },

        # ==================== INTERVIEWS ====================
        # {
        #     "id": "create_interview",
        #     "name": "Create Interview",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "interviews_manager",
        #     "description": "Allows creation of interviews."
        # },
        # {
        #     "id": "read_interview",
        #     "name": "View Interview",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "interviews_manager",
        #     "description": "Allows viewing of interviews."
        # },
        # {
        #     "id": "read_student_interview",
        #     "name": "View Student Interview",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "interviews_manager",
        #     "description": "Allows viewing of student interviews."
        # },
        # {
        #     "id": "complete_interview",
        #     "name": "Complete Interview",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "interviews_manager",
        #     "description": "Allows marking an interview as complete."
        # },
        # {
        #     "id": "schedule_interview",
        #     "name": "Schedule Interview",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "interviews_manager",
        #     "description": "Allows scheduling of interviews."
        # },
        # {
        #     "id": "delete_pending_interview",
        #     "name": "Delete Pending Interview",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "interviews_manager",
        #     "description": "Allows deletion of pending interviews."
        # },

        # ==================== MOTIFS ====================
        {
            "id": "create_motif",
            "name": "Create Motif",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "motifs_manager",
            "description": "Allows creation of motifs."
        },
        {
            "id": "read_motif",
            "name": "View Motif",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "motifs_manager",
            "description": "Allows viewing of motifs."
        },
        {
            "id": "update_motif",
            "name": "Update Motif",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "motifs_manager",
            "description": "Allows updating of motifs."
        },
        {
            "id": "delete_motif",
            "name": "Delete Motif",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "motifs_manager",
            "description": "Allows deletion of motifs."
        },

        # ==================== NATIONALITIES ====================
        # {
        #     "id": "create_nationality",
        #     "name": "Create Nationality",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "nationalities_manager",
        #     "description": "Allows creation of nationalities."
        # },
        # {
        #     "id": "read_nationality",
        #     "name": "View Nationality",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "nationalities_manager",
        #     "description": "Allows viewing of nationalities."
        # },
        # {
        #     "id": "update_nationality",
        #     "name": "Update Nationality",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "nationalities_manager",
        #     "description": "Allows updating of nationalities."
        # },
        # {
        #     "id": "delete_nationality",
        #     "name": "Delete Nationality",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "nationalities_manager",
        #     "description": "Allows deletion of nationalities."
        # },

        # ==================== NOTIFICATION SETTINGS ====================
        {
            "id": "read_notification_setting",
            "name": "View Notification Setting",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notification_settings_manager",
            "description": "Allows viewing of notification settings."
        },
        {
            "id": "update_notification_setting",
            "name": "Update Notification Setting",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notification_settings_manager",
            "description": "Allows updating of notification settings."
        },
        {
            "id": "update_user_notification_setting",
            "name": "Update Notification Setting",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notification_settings_manager",
            "description": "Allows updating of notification settings."
        },
        {
            "id": "read_user_notification_setting",
            "name": "View User Notification Setting",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notification_settings_manager",
            "description": "Allows viewing of user notification settings."
        },
        # Note: UPDATE_USER_NOTIFICATION_SETTING appears twice in the enum; here we use one entry.

        # ==================== NOTIFICATIONS ====================
        {
            "id": "send_notification",
            "name": "Send Notification",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notifications_manager",
            "description": "Allows sending notifications."
        },
        {
            "id": "read_user_notification",
            "name": "View User Notification",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notifications_manager",
            "description": "Allows viewing of user notifications."
        },
        {
            "id": "read_user_notification_sa",
            "name": "View User Notification",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "notifications_manager",
            "description": "Allows viewing of user notifications."
        },
        {
            "id": "read_notification",
            "name": "View Notification",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notifications_manager",
            "description": "Allows viewing of notifications."
        },
        {
            "id": "delete_notification",
            "name": "Delete Notification",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "notifications_manager",
            "description": "Allows deletion of notifications."
        },


        # ==================== PAYMENTS ====================
        {
            "id": "create_new_payment",
            "name": "Create Payment",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "payments_manager",
            "description": "Allows creation of a new payment."
        },
        # {
        #     "id": "create_checkout_session",
        #     "name": "Create Checkout Session",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "payments_manager",
        #     "description": "Allows creation of a checkout session."
        # },
        # {
        #     "id": "verify_payment",
        #     "name": "Verify Payment",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "payments_manager",
        #     "description": "Allows verification of payments."
        # },
        {
            "id": "read_payment",
            "name": "View Payment",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "payments_manager",
            "description": "Allows viewing of payment details."
        },
        {
            "id": "cancel_payment",
            "name": "Cancel Payment",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "payments_manager",
            "description": "Allows cancellation of a payment."
        },

        # ==================== PERMISSIONS CATEGORY ====================
        # {
        #     "id": "permissions_category",
        #     "name": "Permissions Category",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "permissions_manager",
        #     "description": "Handles categorization of permissions."
        # },

        # ==================== REQUESTS ====================
        {
            "id": "create_request",
            "name": "Create Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows creation of a new request."
        },
        {
            "id": "create_request_sa",
            "name": "Create Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows creation of a new request"
        },
        {
            "id": "create_request_by_student",
            "name": "Create Request by Student",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows students to create requests."
        },
        {
            "id": "upload_file",
            "name": "Upload File",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows file uploads for requests."
        },
        {
            "id": "read_request",
            "name": "View Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows viewing of requests."
        },
        {
            "id": "update_request",
            "name": "Update Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows updating of requests."
        },
        {
            "id": "delete_request",
            "name": "Delete Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows deletion of requests."
        },
        {
            "id": "delete_request_sa",
            "name": "Delete Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows deletion of requests."
        },
        {
            "id": "read_request_sa",
            "name": "View Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows viewing of requests."
        },
        # {
        #     "id": "read_student_request",
        #     "name": "View Student Request",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "requests_manager",
        #     "description": "Allows viewing of student requests."
        # },
        {
            "id": "validate_request",
            "name": "Validate Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "requests_manager",
            "description": "Allows validation of requests."
        },

        # ==================== SCHOOL ADMIN REGISTRATION REQUESTS ====================
        {
            "id": "read_request_school_admin",
            "name": "View School Admin Registration Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "school_admin_registration_manager",
            "description": "Allows viewing of school admin registration requests."
        },
        {
            "id": "update_request_school_admin",
            "name": "Update School Admin Registration Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "school_admin_registration_manager",
            "description": "Allows updating of school admin registration requests."
        },
        {
            "id": "delete_request_school_admin",
            "name": "Delete School Admin Registration Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "school_admin_registration_manager",
            "description": "Allows deletion of school admin registration requests."
        },
        # ==================== SCHOOL SITES ====================
        {
            "id": "create_school_site_sa",
            "name": "Create School Site",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows creation of school sites."
        },
        {
            "id": "read_school_sites_sa",
            "name": "View School Sites",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows viewing of school sites."
        },
        {
            "id": "update_school_site_sa",
            "name": "Update School Site",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows updating of school sites."
        },
        {
            "id": "delete_school_site_sa",
            "name": "Delete School Site",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows deletion of school sites."
        },
        {
            "id": "read_school_sites",
            "name": "View School Sites",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows viewing of school sites."
        },
        {
            "id": "update_school_site",
            "name": "Update School Site",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows updating of school sites."
        },
        {
            "id": "delete_school_site",
            "name": "Delete School Site",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows deletion of school sites."
        },
        {
            "id": "assign_school_site_training_levels",
            "name": "Assign Training Levels to School Site",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "school_sites_manager",
            "description": "Allows assignment of training levels to school sites."
        },
        # {
        #     "id": "upload_logo",
        #     "name": "Upload School Site Logo",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "school_sites_manager",
        #     "description": "Allows uploading of school site logos."
        # },
        # {
        #     "id": "upload_signature",
        #     "name": "Upload School Site Signature",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "school_sites_manager",
        #     "description": "Allows uploading of school site signatures."
        # },

        # ==================== SCHOOLS ====================
        {
            "id": "create_school",
            "name": "Create School",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "schools_manager",
            "description": "Allows creation of schools."
        },
        {
            "id": "read_school",
            "name": "View School",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "schools_manager",
            "description": "Allows viewing of schools."
        },
        {
            "id": "update_school",
            "name": "Update School",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "schools_manager",
            "description": "Allows updating of schools."
        },
        {
            "id": "delete_school",
            "name": "Delete School",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "schools_manager",
            "description": "Allows deletion of schools."
        },
        {
            "id": "read_school_sa",
            "name": "View School",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "schools_manager",
            "description": "Allows viewing of schools."
        },
        {
            "id": "import_schools_and_filieres",
            "name": "Import Schools and filieres",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "schools_manager",
            "description": "Allows import of schools and filieres."
        },

        # ==================== SESSIONS ====================
        {
            "id": "create_session",
            "name": "Create Session",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "sessions_manager",
            "description": "Allows creation of sessions."
        },
        {
            "id": "read_session",
            "name": "View Session",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "sessions_manager",
            "description": "Allows viewing of sessions."
        },
        {
            "id": "update_session",
            "name": "Update Session",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "sessions_manager",
            "description": "Allows updating of sessions."
        },
        {
            "id": "delete_session",
            "name": "Delete Session",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "sessions_manager",
            "description": "Allows deletion of sessions."
        },

        # ==================== SETTINGS ====================
        {
            "id": "create_setting",
            "name": "Create Setting",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "settings_manager",
            "description": "Allows creation of application settings."
        },
        {
            "id": "read_setting",
            "name": "View Setting",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "settings_manager",
            "description": "Allows viewing of application settings."
        },
        {
            "id": "update_setting",
            "name": "Update Setting",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "settings_manager",
            "description": "Allows updating of application settings."
        },

        # ==================== STATISTICS ====================
        # {
        #     "id": "read_statistic",
        #     "name": "View Statistic",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "statistics_manager",
        #     "description": "Allows access to application statistics."
        # },

        # ==================== STUDENT CERTIFICATES ====================
        {
            "id": "create_student_certificate",
            "name": "Create Student Certificate",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_certificates_manager",
            "description": "Allows creation of student certificates."
        },
        {
            "id": "read_student_certificate",
            "name": "View Student Certificate",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_certificates_manager",
            "description": "Allows viewing of student certificates."
        },
        {
            "id": "delete_student_certificate",
            "name": "Delete Student Certificate",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_certificates_manager",
            "description": "Allows deletion of student certificates."
        },
        # {
        #     "id": "generate_certificate",
        #     "name": "Generate Certificate",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "student_certificates_manager",
        #     "description": "Allows generation of student certificates."
        # },
        {
            "id": "read_student_certificate_sa",
            "name": "View Student Certificate",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_certificates_manager",
            "description": "Allows viewing of student certificates."
        },
        {
            "id": "delete_student_certificate_sa",
            "name": "Delete Student Certificate",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_certificates_manager",
            "description": "Allows deletion of student certificates."
        },

        # ==================== STUDENT DOCUMENTS PROVIDED ====================
        {
            "id": "admin_upload_student_document",
            "name": "Admin Upload Student Document",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows administrators to upload student documents."
        },
        {
            "id": "create_student_document_provided",
            "name": "Create Student Document Provided",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows creation of provided student documents."
        },
        {
            "id": "update_student_document_provided",
            "name": "Update Student Document Provided",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows updating of provided student documents."
        },
        {
            "id": "rejection_student_document",
            "name": "Reject Student Document",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows rejection of provided student documents."
        },
        {
            "id": "rejection_student_document_sa",
            "name": "Reject Student Document",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows rejection of provided student documents."
        },
        {
            "id": "read_student_document_provided",
            "name": "View Student Document Provided",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows viewing of provided student documents."
        },
        {
            "id": "read_student_document_provided_sa",
            "name": "View Student Document Provided",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows viewing of provided student documents."
        },
        {
            "id": "delete_student_document_provided",
            "name": "Delete Student Document Provided",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows deletion of provided student documents."
        },
        {
            "id": "delete_student_document_provided_sa",
            "name": "Delete Student Document Provided",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_documents_provided_manager",
            "description": "Allows deletion of provided student documents."
        },
        

        # ==================== STUDENT EDUCATION LEVELS ====================
        {
            "id": "create_student_education_level",
            "name": "Create Student Education Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_education_levels_manager",
            "description": "Allows creation of student education levels."
        },
        {
            "id": "update_student_education_level",
            "name": "Update Student Education Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_education_levels_manager",
            "description": "Allows updating of student education levels."
        },
        {
            "id": "delete_student_education_level",
            "name": "Delete Student Education Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_education_levels_manager",
            "description": "Allows deletion of student education levels."
        },
        {
            "id": "read_student_education_level",
            "name": "View Student Education Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_education_levels_manager",
            "description": "Allows viewing of student education levels."
        },
        {
            "id": "read_student_education_level_sa",
            "name": "View Student Education Level",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_education_levels_manager",
            "description": "Allows viewing of student education levels."
        },

        # ==================== STUDENT FILIERES ====================
        {
            "id": "read_student_filiere",
            "name": "View Registration Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of Registration Requests."
        },
        {
            "id": "delete_student_filiere",
            "name": "Delete Registration Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows deletion of registration requests."
        },
        {
            "id": "update_student_filiere",
            "name": "Update Registration Request",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows updating of registration requests."
        },
        {
            "id": "read_student_filiere_sa",
            "name": "View Registration Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration requests."
        },
        {
            "id": "update_student_filiere_sa",
            "name": "Update Registration Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows updating of registration requests."
        },
        {
            "id": "read_student_filiere_detail",
            "name": "View Registration Request Detail",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration request details."
        },
        {
            "id": "read_student_filiere_detail_sa",
            "name": "View Registration Request Detail",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration request details."
        },
        {
            "id": "read_student_filiere_so",
            "name": "View Registration Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration requests."
        },
         {
            "id": "read_student_filiere_detail_so",
            "name": "View Registration Request Detail",
            "category_permission_id": PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration request details."
        },
        {
            "id": "read_student_filiere_m",
            "name": "View Registration Request",
            "category_permission_id": PermissionsCategoryEnum.MINISTRY,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration requests."
        },
         {
            "id": "read_student_filiere_detail_m",
            "name": "View Registration Request Detail",
            "category_permission_id": PermissionsCategoryEnum.MINISTRY,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration request details."
        },
         {
            "id": "read_student_filiere_e",
            "name": "View Registration Request",
            "category_permission_id": PermissionsCategoryEnum.EMBASSY,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration requests."
        },
         {
            "id": "read_student_filiere_detail_e",
            "name": "View Registration Request Detail",
            "category_permission_id": PermissionsCategoryEnum.EMBASSY,
            "permissions_groupes_id": "student_filieres_manager",
            "description": "Allows viewing of registration request details."
        },

        # ==================== STUDENTS ====================
        {
            "id": "create_student",
            "name": "Create Student",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows creation of student accounts."
        },
        {
            "id": "read_student",
            "name": "View Student",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows viewing of student accounts."
        },
        {
            "id": "read_registered_student",
            "name": "View Registered Student",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows viewing of registred students."
        },
        {
            "id": "update_student",
            "name": "Update Student",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows updating of student accounts."
        },
        # {
        #     "id": "change_password_student",
        #     "name": "Change Student Password",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "students_manager",
        #     "description": "Allows changing student passwords."
        # },
        {
            "id": "delete_student",
            "name": "Delete Student",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows deletion of student accounts."
        },
        {
            "id": "read_student_sa",
            "name": "View Student",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows viewing of student accounts."
        },
         {
            "id": "read_registered_student_sa",
            "name": "View Registered Student",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows viewing of registred students."
        },
        {
            "id": "delete_student_sa",
            "name": "Delete Student",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "students_manager",
            "description": "Allows deletion of student accounts."
        },
        {
            "id": "read_student_so",
            "name": "View Student",
            "category_permission_id": PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            "permissions_groupes_id": "students_manager",
            "description": "Allows viewing of student accounts."
        },
          {
            "id": "read_student_m",
            "name": "View Student",
            "category_permission_id": PermissionsCategoryEnum.MINISTRY,
            "permissions_groupes_id": "students_manager",
            "description": "Allows viewing of student accounts."
        },
        {
            "id": "read_student_e",
            "name": "View Student",
            "category_permission_id": PermissionsCategoryEnum.EMBASSY,
            "permissions_groupes_id": "students_manager",
            "description": "Allows viewing of student accounts."
        },

        # ==================== TRAINING LEVELS ====================
        {
            "id": "create_training_level",
            "name": "Create Training Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "training_levels_manager",
            "description": "Allows creation of training levels."
        },
        {
            "id": "read_training_level",
            "name": "View Training Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "training_levels_manager",
            "description": "Allows viewing of training levels."
        },
        {
            "id": "update_training_level",
            "name": "Update Training Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "training_levels_manager",
            "description": "Allows updating of training levels."
        },
        {
            "id": "delete_training_level",
            "name": "Delete Training Level",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "training_levels_manager",
            "description": "Allows deletion of training levels."
        },

        # ==================== WEBSITE IMAGES ====================
        # {
        #     "id": "create_new_website_image",
        #     "name": "Create Website Image",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "website_images_manager",
        #     "description": "Allows creation of new website images."
        # },
        {
            "id": "read_website_images",
            "name": "View Website Images",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "website_images_manager",
            "description": "Allows viewing of website images."
        },
        {
            "id": "update_website_image",
            "name": "Update Website Image",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "website_images_manager",
            "description": "Allows updating of website images."
        },
        {
            "id": "delete_website_image",
            "name": "Delete Website Image",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "website_images_manager",
            "description": "Allows deletion of website images."
        },
        # {
        #     "id": "download_website_image",
        #     "name": "Download Website Image",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "website_images_manager",
        #     "description": "Allows downloading of website images."
        # },

        # ==================== APPLICATIONS ====================
        # {
        #     "id": "read_application",
        #     "name": "View Application",
        #     "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
        #     "permissions_groupes_id": "applications_manager",
        #     "description": "Allows viewing of applications."
        # },
        # {
        #     "id": "read_application_sa",
        #     "name": "View Application",
        #     "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
        #     "permissions_groupes_id": "applications_manager",
        #     "description": "Allows viewing of applications."
        # },

        # ==================== RATINGS ====================
        {
            "id": "read_rating",
            "name": "View Rating",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "ratings_manager",
            "description": "Allows viewing of ratings."
        },
        {
            "id": "read_rating_sa",
            "name": "View Rating",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "ratings_manager",
            "description": "Allows viewing of ratings."
        },
        {
            "id": "activate_rating",
            "name": "Activate Rating",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "ratings_manager",
            "description": "Allows activation of ratings."
        },
        {
            "id": "delete_rating",
            "name": "Delete Rating",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "ratings_manager",
            "description": "Authorizes removal of ratings."
        },
        # Template Lettres (42)
        {
            "id": "create_template_letter",
            "name": "Create Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "template_letters_manager",
            "description": "Allows creation of template letters."
        },
        {
            "id": "read_template_letter",
            "name": "View Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "template_letters_manager",
            "description": "Allows viewing of template letters."
        },
        {
            "id": "update_template_letter",
            "name": "Update Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "template_letters_manager",
            "description": "Allows modification of template letters."
        },
        {
            "id": "delete_template_letter",
            "name": "Delete Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "template_letters_manager",
            "description": "Allows deletion of template letters."
        },

        # Default Template Lettres (43)
        {
            "id": "create_default_template_letter",
            "name": "Create Default Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "default_template_letters_manager",
            "description": "Allows creation of default template letters."
        },
        {
            "id": "read_default_template_letter",
            "name": "View Default Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "default_template_letters_manager",
            "description": "Allows viewing of default template letters."
        },
        {
            "id": "update_default_template_letter",
            "name": "Update Default Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "default_template_letters_manager",
            "description": "Allows modification of default template letters."
        },
        {
            "id": "delete_default_template_letter",
            "name": "Delete Default Template Letter",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "default_template_letters_manager",
            "description": "Allows deletion of default template letters."
        },
        
        # Information Requests (44)
        {
            "id": "create_information_request_sa",
            "name": "Create Information Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "information_requests_manager",
            "description": "Allows creation of information requests."
        },
        {
            "id": "read_information_request_sa",
            "name": "View Information Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "information_requests_manager",
            "description": "Allows viewing of information requests."
        },
        {
            "id": "update_information_request_sa",
            "name": "Update Information Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "information_requests_manager",
            "description": "Allows modification of information requests."
        },
        {
            "id": "update_information_request_status_sa",
            "name": "Update Information Request Status",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "information_requests_manager",
            "description": "Allows modification of information request status."
        },
        {
            "id": "delete_information_request_sa",
            "name": "Delete Information Request",
            "category_permission_id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "permissions_groupes_id": "information_requests_manager",
            "description": "Allows deletion of information requests."
        },
        
        # Legal Documents (45)
        {
            "id": "update_terms_conditions",
            "name": "Update Terms And Conditions",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "legal_documents_manager",
            "description": "Allows modification of Terms And Conditions."
        },
        {
            "id": "update_privacy_policy",
            "name": "Update Privacy Policy",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "legal_documents_manager",
            "description": "Allows modification of Privacy Policy."
        },
        {
            "id": "read_review",
            "name": "View Reviews",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "reviews_manager",
            "description": "Grants access to view and list all reviews submitted by users."
        },
        {
            "id": "read_review_statistics",
            "name": "View Review Statistics",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "reviews_manager",
            "description": "Allows viewing detailed statistics and analytics about reviews."
        },
        {
            "id": "update_review",
            "name": "Update Review",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "reviews_manager",
            "description": "Permits editing of review content and basic information."
        },
        {
            "id": "delete_review",
            "name": "Delete Review",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "reviews_manager",
            "description": "Allows soft deletion (archiving) of reviews."
        },
        {
            "id": "moderate_review",
            "name": "Moderate Review",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "reviews_manager",
            "description": "Authorizes moderation actions: approve, reject, publish, hide reviews."
        },
        {
            "id": "manage_review_features",
            "name": "Manage Review Features",
            "category_permission_id": PermissionsCategoryEnum.TLS_ADMIN,
            "permissions_groupes_id": "reviews_manager",
            "description": "Allows managing special review features like featured status and verification."
        },
       
    ]
    
    # Add permissions if they don't exist
    for permission in permissions_data:
        existing = db.query(Permission).filter(Permission.id == permission["id"]).first()
        if existing:
            # Met à jour les champs si nécessaire
            for key, value in permission.items():
                setattr(existing, key, value)
        else:
            db.add(Permission(**permission))
    db.commit()
