from sqlalchemy.orm import Session
from app.models.v1.permissions_groupe import PermissionsGroup

def seed_permissions_groupes(db: Session):
    """Seed the core permission groups for the application."""
    
    groups_data = [
        # 1 - Access Conditions
        {
            "id": "access_conditions_manager",
            "name": "Access Conditions Manager",
            "description": "Manages admission requirements and eligibility criteria for programs."
        },
        # 2 - Billing
        {
            "id": "billing_manager",
            "name": "Billing Manager",
            "description": "Handles billing information and user billing operations."
        },
        # 3 - Certificates
        {
            "id": "certificates_manager",
            "name": "Certificates Manager",
            "description": "Manages the creation, retrieval, update, and deletion of certificates."
        },
        # 4 - Cities
        # {
        #     "id": "cities_manager",
        #     "name": "Cities Manager",
        #     "description": "Manages city-related data (some actions might be disabled)."
        # },
        # 5 - Contact Messages
        {
            "id": "contact_messages_manager",
            "name": "Contact Messages Manager",
            "description": "Handles operations for reading and deleting contact messages."
        },
        # 6 - Countries
        # {
        #     "id": "countries_manager",
        #     "name": "Countries Manager",
        #     "description": "Manages country-related data."
        # },
        # 7 - Currencies
        # {
        #     "id": "currencies_manager",
        #     "name": "Currencies Manager",
        #     "description": "Manages operations related to currencies."
        # },
        # 7 - Diploma Types (note: duplicate numbering in source; treated here as group 8)
        {
            "id": "diploma_types_manager",
            "name": "Diploma Types Manager",
            "description": "Handles creation, update, and deletion of diploma types."
        },
        # 8 - Documents to Provide (group 9)
        {
            "id": "documents_to_provide_manager",
            "name": "Documents to Provide Manager",
            "description": "Manages documents required for application procedures."
        },
        # 9 - Student documents (group 10)
        # {
        #     "id": "student_documents_manager",
        #     "name": "Student Documents Manager",
        #     "description": "Handles student document operations and validation."
        # },
        # 10 - Domains (group 11)
        {
            "id": "domains_manager",
            "name": "Domains Manager",
            "description": "Manages domain-related information."
        },
        # 11 - Education Levels (group 12)
        # {
        #     "id": "education_levels_manager",
        #     "name": "Education Levels Manager",
        #     "description": "Handles the configuration of education levels."
        # },
        # 12 - Fees (group 13)
        {
            "id": "fees_manager",
            "name": "Fees Manager",
            "description": "Manages fee creation, updating, reading, and deletion."
        },
        # 13 - Filiere School Sites (group 14)
        {
            "id": "filiere_school_sites_manager",
            "name": "Filiere School Sites Manager",
            "description": "Manages the association between filieres and school sites."
        },
        # 14 - Filieres (group 15)
        {
            "id": "filieres_manager",
            "name": "Filieres Manager",
            "description": "Handles operations related to filieres."
        },
        # 15 - Galleries (group 16)
        {
            "id": "galleries_manager",
            "name": "Galleries Manager",
            "description": "Manages the creation, update, and deletion of galleries."
        },
        # 16 - Interviews (group 17)
        # {
        #     "id": "interviews_manager",
        #     "name": "Interviews Manager",
        #     "description": "Handles interview scheduling and related operations."
        # },
        # 17 - Motifs (group 18)
        {
            "id": "motifs_manager",
            "name": "Motifs Manager",
            "description": "Manages motifs associated with various processes."
        },
        # 18 - Nationalities (group 19)
        # {
        #     "id": "nationalities_manager",
        #     "name": "Nationalities Manager",
        #     "description": "Handles operations related to nationalities."
        # },
        # 19 - Notification Settings (group 20)
        {
            "id": "notification_settings_manager",
            "name": "Notification Settings Manager",
            "description": "Manages user notification settings."
        },
        # 20 - Notifications (group 21)
        {
            "id": "notifications_manager",
            "name": "Notifications Manager",
            "description": "Handles sending and reading notifications."
        },
        # 21 - Payments (group 22)
        {
            "id": "payments_manager",
            "name": "Payments Manager",
            "description": "Manages payment processing, session creation, and verification."
        },
        # 22 - Permissions (group 23)
        # {
        #     "id": "permissions_manager",
        #     "name": "Permissions Manager",
        #     "description": "Handles permission categorizations and assignments."
        # },
        # 23 - Requests (group 24)
        {
            "id": "requests_manager",
            "name": "Requests Manager",
            "description": "Manages user and student requests."
        },
        # 24 - Roles (group 25)
        {
            "id": "roles_manager",
            "name": "Roles Manager",
            "description": "Handles role creation, reading, updating, and deletion."
        },
        # 25 - School Admin Registration Requests (group 26)
        {
            "id": "school_admin_registration_manager",
            "name": "School Admin Registration Manager",
            "description": "Manages registration requests for school administrators."
        },
        # 26 - School Sites (group 27)
        {
            "id": "school_sites_manager",
            "name": "School Sites Manager",
            "description": "Handles operations related to school sites."
        },
        # 27 - Schools (group 28)
        {
            "id": "schools_manager",
            "name": "Schools Manager",
            "description": "Manages school data and related operations."
        },
        # 28 - Sessions (group 29)
        {
            "id": "sessions_manager",
            "name": "Sessions Manager",
            "description": "Handles session management and related operations."
        },
        # 29 - Settings (group 30)
        {
            "id": "settings_manager",
            "name": "Settings Manager",
            "description": "Manages application settings."
        },
        # 30 - Statistics (group 31)
        # {
        #     "id": "statistics_manager",
        #     "name": "Statistics Manager",
        #     "description": "Provides access to application statistics."
        # },
        # 31 - Student Certificates (group 32)
        {
            "id": "student_certificates_manager",
            "name": "Student Certificates Manager",
            "description": "Manages operations for student certificates."
        },
        # 32 - Student Documents Provided (group 33)
        {
            "id": "student_documents_provided_manager",
            "name": "Student Documents Provided Manager",
            "description": "Handles administrative management of provided student documents."
        },
        # 33 - Student Education Levels (group 34)
        {
            "id": "student_education_levels_manager",
            "name": "Student Education Levels Manager",
            "description": "Manages information regarding student education levels."
        },
        # 34 - Student Filieres (group 35)
        {
            "id": "student_filieres_manager",
            "name": "Student Filieres Manager",
            "description": "Handles assignment and management of student filieres."
        },
        # 35 - Students (group 36)
        {
            "id": "students_manager",
            "name": "Students Manager",
            "description": "Manages student data and operations."
        },
        # 36 - Training Levels (group 37)
        {
            "id": "training_levels_manager",
            "name": "Training Levels Manager",
            "description": "Handles configuration and management of training levels."
        },
        # 37 - Users (group 38)
        {
            "id": "users_manager",
            "name": "Users Manager",
            "description": "Manages user accounts, passwords, and roles."
        },
        # 38 - Website Images (group 39)
        {
            "id": "website_images_manager",
            "name": "Website Images Manager",
            "description": "Handles website image uploads, updates, and downloads."
        },
        # 39 - Reviews (group 40)
        {
            "id": "reviews_manager",
            "name": "Reviews Manager",
            "description": "Manages user reviews and feedback."
        },
        # 40 - Applications (group 41)
        # {
        #     "id": "applications_manager",
        #     "name": "Applications Manager",
        #     "description": "Handles application submissions and reviews."
        # },
        # 41 - Ratings (group 42)
        {
            "id": "ratings_manager",
            "name": "Ratings Manager",
            "description": "Manages ratings operations and activations."
        },
        {
            "id": "template_letters_manager",
            "name": "Template Letters Manager",
            "description": (
                "Manages operations related to template letters: "
                "creation, consultation, update, and deletion."
            )
        },
        # 43 - Default Template Lettres
        {
            "id": "default_template_letters_manager",
            "name": "Default Template Letters Manager",
            "description": (
                "Handles default templates linked to the communication system: "
                "reference management, associations, and default logic."
            )
        },
         # 44 - Information Requests
        {
            "id": "information_requests_manager",
            "name": "Information Requests Manager",
            "description": "Manages operations for information requests."
        },
        
        # 45 - Update Legal Documents
        {
            "id": "legal_documents_manager",
            "name": "Legal Document Manager",
            "description": "Manages operations for legal documents."
        },
        # 46 - Reviews
        {
            "id": "reviews_manager",
            "name": "Reviews Manager",
            "description": "Manages customer reviews and feedback including moderation, features, and analytics."
        }
       
    ]
    
    # Add groups if they don't exist
    for group in groups_data:
        existing_group = db.query(PermissionsGroup).filter(PermissionsGroup.id == group["id"]).first()
        if existing_group:
            # Met à jour les attributs du groupe existant
            for key, value in group.items():
                setattr(existing_group, key, value)
        else:
            db.add(PermissionsGroup(**group))
    
    db.commit()
