from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.user_role import user_roles
from app.models.v1.user_notification import UserNotification
from app.models.v1.role import Role
from app.models.v1.action_history import ActionHistory
from app.models.v1.currency import Currency
from app.models.v1.website_image import WebsiteImage
from app.models.v1.billing_info import BillingInfo
from app.models.v1.payment import Payment
from app.utils.database import Base

class User(Base):
    __tablename__ = "users"

    # Unique identifier for each user
    id = Column(Integer, primary_key=True, index=True)

    # User's first name
    first_name = Column(String(255), nullable=False)

    # User's last name
    last_name = Column(String(255), nullable=False)    

    # User's email address, must be unique
    email = Column(String(191), unique=True)

    # User's phone number
    phone = Column(String(191), nullable=False)

    # User's address
    address = Column(String(255), nullable=True)

    # User's password, stored as a hash
    password = Column(String(255))

    # Profile information for the user
    profile = Column(String(255), nullable=True)

    # Indicates if the user account is active
    is_active = Column(Boolean, default=True)

    # Foreign key linking to the user who created this user account
    created_by_id = Column(Integer, ForeignKey("users.id"))

    # Relationship to the User model for tracking who created the user
    created_by = relationship("User", remote_side=[id], back_populates="users")

    # Foreign key linking to the Country of this user account
    country_id = Column(Integer, ForeignKey("countries.id"))

    # Relationship to the Country model for Country of the user
    country = relationship("Country", back_populates="users")

    # Foreign key linking to the currency of this user account
    currency_id = Column(Integer, ForeignKey("currencies.id"))

    # Relationship to the Currency model for Currency of the user
    currency = relationship("Currency", back_populates="users")

    # Timestamp for when the user was created
    created_at = Column(DateTime, default=func.now())

    # Timestamp for the last update to the user record
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Many-to-many relationship with Role
    roles = relationship('Role', secondary=user_roles, back_populates='users')
    
    # School ID - Foreign Key to the School model
    school_id = Column(Integer, ForeignKey("schools.id"))

    # Relationship to the School model
    school = relationship("School", back_populates="user")

    # Relationship to track students created by this user
    students = relationship('Student', back_populates='created_by')

    # Self-referential relationship to track users created by this user
    users = relationship('User', remote_side=[created_by_id], back_populates='created_by')

    # Relationship to Filiere model for tracking created filieres
    created_filiere_by = relationship('Filiere', back_populates='created_by')

    # Relationship to AccessCondition model for tracking created access conditions
    created_access_condition_by = relationship('AccessCondition', back_populates='created_by')
    
    # One-to-many relationship for updated student filieres
    updated_student_filieres = relationship("StudentFiliere", foreign_keys="[StudentFiliere.updated_by_id]", back_populates="updated_by")

    # One-to-many relationship for validated student filieres
    validated_student_filieres = relationship("StudentFiliere", foreign_keys="[StudentFiliere.validated_by_id]", back_populates="validated_by")

    # Relationship to StudentEducationLevel for tracking education levels validated by this user
    student_education_levels = relationship('StudentEducationLevel', back_populates='validated_by')

    # Relationship to StudentDocumentProvided for tracking documents validated by this user
    student_documents_provided = relationship('StudentDocumentProvided', back_populates='validated_by')
    
    # Relationship to UserNotification for notifications of this user
    notifications = relationship("UserNotification", back_populates="user")

    # Relationship to Notification for tracking notifications sent by this user
    notifications_sent = relationship("Notification", back_populates="sent_by")
    
    # Relationship to Interview for interviews scheduled by this user
    interviews = relationship("Interview", back_populates="scheduled_by")
    
    # Relationship to Payment for payments created by this user
    payments_created = relationship("Payment", back_populates="created_by", foreign_keys=[Payment.created_by_id])

    # Relationship to Payment for payments canceled by this user
    payments_cancelled = relationship("Payment", back_populates="cancelled_by", foreign_keys=[Payment.cancelled_by_id])

    # Relationship to ActionHistory for actions history of this user
    actions_history = relationship("ActionHistory", back_populates="user")

    # Relationship to WebsiteImage for tracking created WebsiteImages
    website_images = relationship("WebsiteImage", back_populates="created_by")

    # Relationship to Gallery for tracking created Galleries
    galleries = relationship("Gallery", back_populates="created_by")

    # Relationship to BillingInfo for billing of this user
    billing_info = relationship("BillingInfo", back_populates="user")

    # Relationship to NotificationSettingUser for notification settings of this user
    notification_settings = relationship("NotificationSettingUser", back_populates="user")
    
    # Relationship to SchoolAdminRegistrationRequest for tracking created SchoolAdminRegistrationRequest
    admin_request = relationship("SchoolAdminRegistrationRequest", uselist=False, back_populates="user")
    
    @property
    def permissions(self) -> list:
        """
        Returns a list of unique permission IDs associated with the user via their roles.
        
        This property aggregates the permissions from each role and returns them as a list.
        """
        ids = set()
        for role in self.roles:
            for permission in role.permissions:
                ids.add(permission.id)
        return list(ids)
