from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Enum as SqlEnum,
    select,
    Float,
    Text,
    ARRAY,
)
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, column_property
from app.models.v1.school_site_training_level import school_site_training_level
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession
from app.models.v1.filiere import Filiere
from sqlalchemy.ext.hybrid import hybrid_property
from app.models.v1.rating import Rating
from enum import Enum
from sqlalchemy import literal_column,and_


class Language(str, Enum):
    french = "French"  # Represents a french school
    english = "English"  # Represents a english school
    other = "Other"


class SchoolSite(Base):
    __tablename__ = "school_sites"  # Name of the table in the database

    # Primary key for the School site model
    id = Column(Integer, primary_key=True, index=True)

    # Name of the school site (non-nullable)
    name = Column(String(255), nullable=False)

    emails = Column(ARRAY(String), nullable=True)  # Stock a list of emails
    phones = Column(ARRAY(String), nullable=True)  # Stock a list of numbers

    # Website URL for the school site (nullable)
    website = Column(String(255), nullable=True)

    # Signature URL for the school site (nullable)
    signature = Column(String(255), nullable=True)

    # Physical address of the school site (nullable)
    address = Column(String(255), nullable=True)

    # Description of the school site (nullable)
    description = Column(Text, nullable=True)

    language = Column(SqlEnum(Language), nullable=True)

    custom_language = Column(String, nullable=True)  # Stores custom input from the user

    education_system = Column(SqlEnum(Language), nullable=True)

    custom_education_system = Column(
        String, nullable=True
    )  # Stores custom input from the user

    services_offered = Column(
        ARRAY(String), nullable=True
    )  # Liste de services (ex: ["hébergement", "prêt étudiant"])

    # Average tuition fee (e.g., yearly or per semester)
    average_tuition_fee = Column(Float, nullable=True)

    # List of facilities provided (e.g., library, labs, sports)
    facilities = Column(Text, nullable=True)

    # Indicates if the school SITE is currently active
    is_active = Column(Boolean, default=True)

    # Timestamps for record creation and updates
    created_at = Column(
        DateTime, default=func.now()
    )  # Timestamp for when the record was created
    updated_at = Column(
        DateTime, default=func.now(), onupdate=func.now()
    )  # Timestamp for when the record was last updated

    # Foreign key relationship to the Country model
    country_id = Column(Integer, ForeignKey("countries.id"))
    country = relationship("Country", back_populates="school_sites")

    # Foreign key relationship to the City model
    city_id = Column(Integer, ForeignKey("cities.id"))
    city = relationship("City", back_populates="school_sites")

    # School ID - Foreign Key to the School model
    school_id = Column(Integer, ForeignKey("schools.id"))

    # Relationship to the School model
    school = relationship("School", back_populates="school_sites")

    # Many-to-many relationship with TrainingLevel model
    training_levels = relationship(
        "TrainingLevel",
        secondary=school_site_training_level,
        back_populates="school_sites",
    )

    student_sessions = relationship("StudentSession", back_populates="school_site")

    # Relationship to the FiliereSchoolSiteSession model (sessions offered by this school site)
    filiere_school_site_sessions = relationship(
        "FiliereSchoolSiteSession", back_populates="school_site"
    )

    # Many-to-many relationship with Filiere model via FiliereSchoolSiteSession
    filieres = relationship(
        "Filiere",
        secondary="filiere_school_site_sessions",
        primaryjoin="SchoolSite.id == FiliereSchoolSiteSession.school_site_id",
        secondaryjoin="FiliereSchoolSiteSession.filiere_id == Filiere.id",
        viewonly=True,
    )

    # Sous-requête pour calculer la moyenne des ratings pour chaque school_site
    average_rating = column_property(
        select(
            func.coalesce(
                select(func.avg(Rating.rating))
                .where(
                    Rating.school_site_id == literal_column("school_sites.id"),
                    Rating.is_active == True,
                )
                .correlate_except(Rating)
                .label("average_rating"),
                0,
            )
        ).scalar_subquery()
    )

    # Relationship to Rating for ratings for this school site
    ratings = relationship("Rating", back_populates="school_site")

    # Relationship to the StudentSession model
    student_sessions = relationship(
        "StudentSession", back_populates="school_site"
    )  # Link to student sessions

    @hybrid_property
    def count_ratings(self):
        return len([r for r in self.ratings if r.is_active])

    @count_ratings.expression
    def count_ratings(cls):
        return (
            select(func.count(Rating.id))
            .where(Rating.school_site_id == cls.id, Rating.is_active == True)
            .label("count_ratings")
        )

    @hybrid_property
    def count_one_star_ratings(self):
        return len([r for r in self.ratings if r.rating == 1 and r.is_active])

    @count_one_star_ratings.expression
    def count_one_star_ratings(cls):
        return (
            select(func.count(Rating.id))
            .where(
                Rating.school_site_id == cls.id,
                Rating.rating == 1,
                Rating.is_active == True,
            )
            .label("count_one_star_ratings")
        )

    @hybrid_property
    def count_two_star_ratings(self):
        return len([r for r in self.ratings if r.rating == 2 and r.is_active])

    @count_two_star_ratings.expression
    def count_two_star_ratings(cls):
        return (
            select(func.count(Rating.id))
            .where(
                Rating.school_site_id == cls.id,
                Rating.rating == 2,
                Rating.is_active == True,
            )
            .label("count_two_star_ratings")
        )

    @hybrid_property
    def count_three_star_ratings(self):
        return len([r for r in self.ratings if r.rating == 3 and r.is_active])

    @count_three_star_ratings.expression
    def count_three_star_ratings(cls):
        return (
            select(func.count(Rating.id))
            .where(
                Rating.school_site_id == cls.id,
                Rating.rating == 3,
                Rating.is_active == True,
            )
            .label("count_three_star_ratings")
        )

    @hybrid_property
    def count_four_star_ratings(self):
        return len([r for r in self.ratings if r.rating == 4 and r.is_active])

    @count_four_star_ratings.expression
    def count_four_star_ratings(cls):
        return (
            select(func.count(Rating.id))
            .where(
                Rating.school_site_id == cls.id,
                Rating.rating == 4,
                Rating.is_active == True,
            )
            .label("count_four_star_ratings")
        )

    @hybrid_property
    def count_five_star_ratings(self):
        return len([r for r in self.ratings if r.rating == 5 and r.is_active])

    @count_five_star_ratings.expression
    def count_five_star_ratings(cls):
        return (
            select(func.count(Rating.id))
            .where(
                Rating.school_site_id == cls.id,
                Rating.rating == 5,
                Rating.is_active == True,
            )
            .label("count_five_star_ratings")
        )
