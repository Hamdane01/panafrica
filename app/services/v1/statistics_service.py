from sqlalchemy.orm import Session
from fastapi import HTTPException
from sqlalchemy.sql import func
from app.models.v1.rating import Rating
from app.models.v1.student import Student as StudentModel
from app.models.v1.student_document_provided import StudentDocumentProvided
from app.models.v1.student_education_level import StudentEducationLevel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from sqlalchemy import case,and_,extract,or_
from app.models.v1.student_filiere import ApplicationStatus
from datetime import date
from typing import Optional
from app.models.v1.role import Role as RoleModel

from app.models.v1.user import User
from app.schemas.v1.permission import PermissionsCategoryEnum
from app.models.v1.permissions_category import PermissionsCategory as PermissionsCategoryModel
from app.utils.cache_utils import cache_json, cache_json_with_params

# Returns the total number of students.

# Args:
#     db (Session): The database session.

# Returns:
#     int: Total student count.
@cache_json(
    namespace="stats", 
    prefix="total_students", 
    expire=60*30
)
def get_total_student_count(
    db: Session
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        count = db.query(func.count(StudentModel.id))\
              .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)\
              .filter(StudentSessionModel.session_id == setting.session_id)\
              .scalar()  # Use .scalar() to get the count as an integer
    
        return count
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    

# Returns the number of students grouped by gender.

# Args:
#     db (Session): The database session.

# Returns:
#     Dict[str, int]: Counts of male and female students.
@cache_json(
    namespace="stats", 
    prefix="student_gender", 
    expire=60*30
)
def get_student_count_by_gender(
    db: Session
):
    try:
        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
    
        result = (
            db.query(StudentModel.gender, func.count(StudentModel.id).label("student_count"))
            .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)\
            .filter(StudentSessionModel.session_id == setting.session_id)\
            .group_by(StudentModel.gender)
            .all()
       )
        return {row.gender: row.student_count for row in result}
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the number of students grouped by age ranges.

# Args:
#     db (Session): The database session.

# Returns:
#     Dict[str, int]: Counts of students in different age ranges.
@cache_json(
    namespace="stats", 
    prefix="student_age"
)
def get_student_count_by_age_group(
    db: Session
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        age_groups = (
            db.query(
                case(
                    (func.extract('year', func.age(StudentModel.date_of_birth)) < 18, "Under 18"),
                    (func.extract('year', func.age(StudentModel.date_of_birth)).between(18, 25), "18-25"),
                    (func.extract('year', func.age(StudentModel.date_of_birth)).between(26, 35), "26-35"),
                    (func.extract('year', func.age(StudentModel.date_of_birth)).between(36, 45), "36-45"),
                    (func.extract('year', func.age(StudentModel.date_of_birth)) > 45, "Over 45")
                ).label("age_group"),
                func.count(StudentModel.id).label("student_count")
            )
            .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)  # Ensure this join fits your model setup
            .filter(StudentSessionModel.session_id == setting.session_id)  # Filter by session ID
            .group_by("age_group")
            .all()
        )

        return {row.age_group: row.student_count for row in age_groups}
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the number of students grouped by country.

# Args:
#     db (Session): The database session.

# Returns:
#     List[Dict[str, Any]]: List of countries with student counts.
@cache_json(
    namespace="stats", 
    prefix="student_country", 
    expire=60*30
)
def get_student_count_by_country(
    db: Session
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        result = (
            db.query(CountryModel.name, func.count(StudentModel.id).label("student_count"))
            .join(NationalityModel, NationalityModel.country_id == CountryModel.id)
            .join(StudentModel, StudentModel.nationality_id == NationalityModel.id)
            .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)  # Ensure this join fits your model setup
            .filter(StudentSessionModel.session_id == setting.session_id)  # Filter by session ID
            .group_by(CountryModel.name)
            .all()
        )
        return [{"country": row.name, "student_count": row.student_count} for row in result]
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the total number of registred students.

# Args:
#     db (Session): The database session.

# Returns:
#     int: Total registred student count.
@cache_json(
    namespace="stats", 
    prefix="total_registrations", 
    expire=60*30
)
def get_total_registration_count(
    db: Session
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        count = db.query(func.count(StudentModel.id))\
              .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)\
              .filter(StudentSessionModel.session_id == setting.session_id, StudentSessionModel.filiere_id != None)\
              .scalar()  # Use .scalar() to get the count as an integer
    
        return count
    except HTTPException as e:
        raise e    
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the total number of registration requests.

# Args:
#     db (Session): The database session.

# Returns:
#     int: Total of registration requests.
@cache_json(
    namespace="stats", 
    prefix="registration_requests", 
    expire=60*30
)
def get_total_registration_requests(
    db: Session, 
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,  
    end_date: Optional[date] = None
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
                
        query = db.query(func.count(StudentModel.id))\
              .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)\
              .join(StudentFiliereModel, StudentModel.id == StudentFiliereModel.student_id)\
              .filter(StudentSessionModel.session_id == setting.session_id)\
              
        # Apply date filters only if the dates are provided
        if start_date:
            query = query.filter(StudentFiliereModel.created_at >= start_date)
        if end_date:
            query = query.filter(StudentFiliereModel.created_at <= end_date)

        if user_id:
            query = query.filter( or_( StudentFiliereModel.updated_by_id == user_id,StudentFiliereModel.validated_by_id == user_id))

        count = query.scalar()  # Use .scalar() to get the count as an integer
    
        return count
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the total number of approved registration requests.

# Args:
#     db (Session): The database session.

# Returns:
#     int: Total of approved registration requests.
@cache_json(
    namespace="stats", 
    prefix="approved_registrations", 
    expire=60*30
)
def get_total_approved_registration_requests(
    db: Session, 
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,  
    end_date: Optional[date] = None
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        

        query = db.query(func.count(StudentModel.id))\
              .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)\
              .join(StudentFiliereModel, StudentModel.id == StudentFiliereModel.student_id)\
              .filter(StudentSessionModel.session_id == setting.session_id,StudentFiliereModel.status==ApplicationStatus.enrolled)\
              
              
        # Apply date filters only if the dates are provided
        if start_date:
            query = query.filter(StudentFiliereModel.validation_date >= start_date)
        if end_date:
            query = query.filter(StudentFiliereModel.validation_date <= end_date)

        if user_id:
            query = query.filter( or_( StudentFiliereModel.updated_by_id == user_id,StudentFiliereModel.validated_by_id == user_id))

        count = query.scalar()  # Use .scalar() to get the count as an integer
    
        return count
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the total number of rejected registration requests.

# Args:
#     db (Session): The database session.

# Returns:
#     int: Total of rejected registration requests.
@cache_json(
    namespace="stats", 
    prefix="rejected_registrations", 
    expire=60*30
)
def get_total_rejected_registration_requests(
    db: Session, 
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,  
    end_date: Optional[date] = None
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        
        query = db.query(func.count(StudentModel.id))\
              .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)\
              .join(StudentFiliereModel, StudentModel.id == StudentFiliereModel.student_id)\
              .filter(StudentSessionModel.session_id == setting.session_id,StudentFiliereModel.status==ApplicationStatus.rejected)\
              
              
        # Apply date filters only if the dates are provided
        if start_date:
            query = query.filter(StudentFiliereModel.validation_date >= start_date)
        if end_date:
            query = query.filter(StudentFiliereModel.validation_date <= end_date)

        if user_id:
            query = query.filter( or_( StudentFiliereModel.updated_by_id == user_id,StudentFiliereModel.validated_by_id == user_id))

        count = query.scalar()  # Use .scalar() to get the count as an integer
    
        return count
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the total number of pending registration requests.

# Args:
#     db (Session): The database session.

# Returns:
#     int: Total of pending registration requests.
@cache_json(
    namespace="stats", 
    prefix="pending_registrations", 
    expire=60*30
)
def get_total_pending_registration_requests(
    db: Session, 
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,  
    end_date: Optional[date] = None
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        query = db.query(func.count(StudentModel.id))\
              .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)\
              .join(StudentFiliereModel, StudentModel.id == StudentFiliereModel.student_id)\
              .filter(StudentSessionModel.session_id == setting.session_id,StudentFiliereModel.status==ApplicationStatus.pending)\
              
              
        # Apply date filters only if the dates are provided
        if start_date:
            query = query.filter(StudentFiliereModel.created_at >= start_date)
        if end_date:
            query = query.filter(StudentFiliereModel.created_at <= end_date)

        if user_id:
            query = query.filter( or_( StudentFiliereModel.updated_by_id == user_id,StudentFiliereModel.validated_by_id == user_id))

        count = query.scalar()  # Use .scalar() to get the count as an integer

        count = query.scalar()  # Use .scalar() to get the count as an integer
    
        return count
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


# Returns the number of students grouped by school site.

# Args:
#     db (Session): The database session.

# Returns:
#     List[Dict[str, Any]]: List of school sites with student counts.
@cache_json(
    namespace="stats", 
    prefix="student_by_school", 
    expire=60*30
)
def get_registered_student_count_by_school_site(
    db: Session, 
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,  
    end_date: Optional[date] = None
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
         
        query = (db.query(SchoolSiteModel.name, func.count(StudentModel.id).label("student_count"))
            .join(FiliereSchoolSiteSessionModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)
            .join(FiliereModel, FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id)
            .join(StudentSessionModel, StudentSessionModel.filiere_id == FiliereModel.id)
            .join(StudentModel, StudentModel.id == StudentSessionModel.student_id)
            .join(
                StudentFiliereModel,
                and_(
                    StudentFiliereModel.student_id == StudentModel.id,
                    StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id,
                    StudentFiliereModel.status == ApplicationStatus.enrolled
                )
            )
            .filter(StudentSessionModel.session_id == setting.session_id))  # Use actual session_id as needed
            
              
              
        # Apply date filters only if the dates are provided
        if start_date:
            query = query.filter(StudentFiliereModel.created_at >= start_date)
        if end_date:
            query = query.filter(StudentFiliereModel.created_at <= end_date)

        if user_id:
            query = query.filter( or_( StudentFiliereModel.updated_by_id == user_id,StudentFiliereModel.validated_by_id == user_id))
    
        result = query.group_by(SchoolSiteModel.name).all()
        
        return [{"school_site": row.name, "student_count": row.student_count} for row in result]
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


@cache_json(
    namespace="stats", 
    prefix="student_by_filiere", 
    expire=60*30
)
def get_registered_student_count_by_filiere(
    db: Session, 
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,  
    end_date: Optional[date] = None
):
    # Returns the number of students grouped by filiere.

    # Args:
    #     db (Session): The database session.

    # Returns:
    #     List[Dict[str, Any]]: List of filieres with student counts.

    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        query = ( db.query(FiliereModel.name, func.count(StudentModel.id).label("student_count"))
            .join(StudentSessionModel, StudentModel.id == StudentSessionModel.student_id)
            .join(FiliereModel, StudentSessionModel.filiere_id == FiliereModel.id)
            .join(
                StudentFiliereModel,
                and_(
                    StudentFiliereModel.student_id == StudentModel.id,
                    StudentFiliereModel.status == ApplicationStatus.enrolled
                )
            )
            .filter(StudentSessionModel.session_id == setting.session_id)  # Use actual session_id as needed
            .group_by(FiliereModel.name))
            
              
        
              
        # Apply date filters only if the dates are provided
        if start_date:
            query = query.filter(StudentFiliereModel.created_at >= start_date)
        if end_date:
            query = query.filter(StudentFiliereModel.created_at <= end_date)

        if user_id:
            query = query.filter( or_( StudentFiliereModel.updated_by_id == user_id,StudentFiliereModel.validated_by_id == user_id))

        result =query.all()

        return [{"filiere": row.name, "student_count": row.student_count} for row in result]
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


@cache_json(
    namespace="stats", 
    prefix="student_by_school_filiere", 
    expire=60*30
)
def get_registered_student_count_by_school_and_filiere(
    db: Session, 
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,  
    end_date: Optional[date] = None
):
    # Returns the number of students grouped by school site and filiere.

    # Args:
    #     db (Session): The database session.
    #     user_id (Optional[int]): Filter by user ID.
    #     start_date (Optional[date]): Filter by start date.
    #     end_date (Optional[date]): Filter by end date.

    # Returns:
    #     Dict: Registered student count by school site and filiere.

    try:
        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        query = (db.query(
                SchoolSiteModel.name.label("school_site_name"),
                FiliereModel.name.label("filiere_name"),
                func.count(StudentModel.id).label("student_count")
            )
            .join(FiliereSchoolSiteSessionModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)
            .join(FiliereModel, FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id)
            .join(StudentSessionModel, StudentSessionModel.filiere_id == FiliereModel.id)
            .join(StudentModel, StudentModel.id == StudentSessionModel.student_id)
            .join(
                StudentFiliereModel,
                and_(
                    StudentFiliereModel.student_id == StudentModel.id,
                    StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id,
                    StudentFiliereModel.status == ApplicationStatus.enrolled
                )
            )
            .filter(StudentSessionModel.session_id == setting.session_id)  # Use actual session_id as needed
            )
            
              
              
        # Apply date filters only if the dates are provided
        if start_date:
            query = query.filter(StudentFiliereModel.created_at >= start_date)
        if end_date:
            query = query.filter(StudentFiliereModel.created_at <= end_date)

        if user_id:
            query = query.filter( or_( StudentFiliereModel.updated_by_id == user_id,StudentFiliereModel.validated_by_id == user_id))
    
        result = query.group_by(SchoolSiteModel.name, FiliereModel.name).all()
        
        return [
            {
                "school_site": row.school_site_name,
                "filiere": row.filiere_name,
                "student_count": row.student_count
            }
            for row in result
        ]
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@cache_json_with_params(
    namespace="stats", 
    prefix="registration_count_by_period", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_registration_count_by_period(
    db: Session, 
    period: str = "monthly"
):
    """
    Returns the number of registrations grouped by the specified time period.

    Args:
        db (Session): The database session.
        period (str): The period for grouping ('monthly' or 'yearly').

    Returns:
        List[Dict[str, Any]]: List of registration counts grouped by time period.
    """
    if period == "monthly":
        period_field = extract('month', StudentFiliereModel.validation_date)
    elif period == "yearly":
        period_field = extract('year', StudentFiliereModel.validation_date)
    else:
        raise ValueError("Invalid period. Choose 'monthly' or 'yearly'.")

    result = (
        db.query(
            period_field.label("period"),
            func.count(StudentFiliereModel.id).label("registration_count")
        )
        .filter(StudentFiliereModel.status==ApplicationStatus.enrolled)
        .group_by(period_field)
        .all()
    )

    return [{"period": row.period, "registration_count": row.registration_count} for row in result]


def calculate_age(birth_date):
    """Calcule l'âge à partir d'une date de naissance."""
    today = date.today()
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


@cache_json(
    namespace="stats", 
    prefix="global_stats", 
    expire=60*30
)
def get_statistics(
    session: Session
):
    stats = {}

    # 1. Nombre total d’étudiants
    stats['total_students'] = session.query(func.count(StudentModel.id)).scalar()

    # 2. Répartition par genre
    gender_distribution = (
        session.query(StudentModel.gender, func.count(StudentModel.id))
        .group_by(StudentModel.gender)
        .all()
    )
    stats['gender_distribution'] = {gender: count for gender, count in gender_distribution}

    # 3. Âge moyen, minimum et maximum
    # On récupère uniquement les dates de naissance non nulles
    birth_dates = session.query(StudentModel.date_of_birth).filter(StudentModel.date_of_birth.isnot(None)).all()
    ages = [calculate_age(birth_date) for (birth_date,) in birth_dates]
    if ages:
        stats['age_average'] = sum(ages) / len(ages)
        stats['age_min'] = min(ages)
        stats['age_max'] = max(ages)
    else:
        stats['age_average'] = stats['age_min'] = stats['age_max'] = None

    # 4. Répartition géographique
    # Par Nationalité
    nationality_distribution = (
        session.query(NationalityModel.name, func.count(StudentModel.id))
        .join(StudentModel, StudentModel.nationality_id == NationalityModel.id)
        .group_by(NationalityModel.name)
        .all()
    )
    stats['students_by_nationality'] = {name: count for name, count in nationality_distribution}

    # Par Pays
    country_distribution = (
        session.query(CountryModel.name, func.count(StudentModel.id))
        .join(StudentModel, StudentModel.country_id == CountryModel.id)
        .group_by(CountryModel.name)
        .all()
    )
    stats['students_by_country'] = {name: count for name, count in country_distribution}

    # 5. Statut d’activation et validation d’email
    activation_status = (
        session.query(StudentModel.is_active, func.count(StudentModel.id))
        .group_by(StudentModel.is_active)
        .all()
    )
    stats['activation_status'] = {active: count for active, count in activation_status}

    email_verification_status = (
        session.query(StudentModel.email_verified, func.count(StudentModel.id))
        .group_by(StudentModel.email_verified)
        .all()
    )
    stats['email_verification_status'] = {verified: count for verified, count in email_verification_status}

    # 6. Nombre de Documents fournis par étudiant
    documents_by_student = (
        session.query(StudentModel.id, func.count(StudentDocumentProvided.id))
        .join(StudentDocumentProvided, StudentDocumentProvided.student_id == StudentModel.id)
        .group_by(StudentModel.id)
        .all()
    )
    stats['documents_provided_per_student'] = {student_id: count for student_id, count in documents_by_student}

    # 7. Niveaux d’éducation
    education_levels_distribution = (
        session.query(StudentEducationLevel.name, func.count(StudentEducationLevel.id))
        .group_by(StudentEducationLevel.name)
        .all()
    )
    stats['education_levels_distribution'] = {level: count for level, count in education_levels_distribution}

    # 8. Filières (distribution par status)
    filieres_distribution = (
        session.query(StudentFiliereModel.status, func.count(StudentFiliereModel.id))
        .group_by(StudentFiliereModel.status)
        .all()
    )
    stats['filieres_distribution'] = {status: count for status, count in filieres_distribution}

    # 9. Évaluations et notes
    avg_rating, rating_count = session.query(func.avg(Rating.rating), func.count(Rating.id)).one()
    stats['ratings_average'] = avg_rating
    stats['ratings_count'] = rating_count

    # 10. Tendances d’inscription par mois (en utilisant la fonction PostgreSQL date_trunc)
    inscription_trends = (
        session.query(
            func.date_trunc('month', StudentModel.created_at).label('month'),
            func.count(StudentModel.id)
        )
        .group_by('month')
        .order_by('month')
        .all()
    )
    # Formatage du mois en chaîne au format 'YYYY-MM'
    stats['inscription_trends'] = {
        trend[0].strftime('%Y-%m') if trend[0] is not None else None: trend[1] for trend in inscription_trends
    }

    return stats


# Returns detailed statistics about student applications and their status.
# 
# Args:
#     db (Session): The database session.
#     school_site_id (Optional[int]): Filter by school site ID.
#     filiere_id (Optional[int]): Filter by filiere ID.
#     start_date (Optional[date]): Filter by start date.
#     end_date (Optional[date]): Filter by end date.
# 
# Returns:
#     Dict: Detailed application statistics.

@cache_json_with_params(
    namespace="stats", 
    prefix="application_stats", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_application_statistics(
    db: Session, 
    school_site_id: Optional[int] = None, 
    filiere_id: Optional[int] = None,
    start_date: Optional[date] = None, 
    end_date: Optional[date] = None
):
    try:
        # Base query for student filiere applications
        query = db.query(StudentFiliereModel)
        
        # Apply filters if provided
        if school_site_id:
            query = query.join(FiliereSchoolSiteSessionModel, 
                              StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                       .filter(FiliereSchoolSiteSessionModel.school_site_id == school_site_id)
        
        if filiere_id:
            query = query.join(FiliereSchoolSiteSessionModel, 
                              StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                       .filter(FiliereSchoolSiteSessionModel.filiere_id == filiere_id)
        
        if start_date:
            query = query.filter(StudentFiliereModel.created_at >= start_date)
            
        if end_date:
            query = query.filter(StudentFiliereModel.created_at <= end_date)
        
        # Get total applications count
        total_applications = query.count()
        
        # Get applications by status
        status_counts = db.query(StudentFiliereModel.status, func.count(StudentFiliereModel.id).label('count'))\
                         .filter(query.whereclause)\
                         .group_by(StudentFiliereModel.status)\
                         .all()
        
        # Get average processing time (from creation to validation)
        avg_processing_time = db.query(
            func.avg(
                func.extract('epoch', StudentFiliereModel.updated_at - StudentFiliereModel.created_at) / 86400
            ).label('avg_days')
        ).filter(
            query.whereclause,
            StudentFiliereModel.validated_by_id.isnot(None)
        ).scalar()
        
        # Get conversion rates
        pending_count = next((count for status, count in status_counts if status == 'Pending'), 0)
        validated_count = next((count for status, count in status_counts if status == 'Validated'), 0)
        accepted_count = next((count for status, count in status_counts if status == 'Accepted'), 0)
        enrolled_count = next((count for status, count in status_counts if status == 'Enrolled'), 0)
        rejected_count = next((count for status, count in status_counts if status == 'Rejected'), 0)
        
        # Calculate conversion rates
        validation_rate = (validated_count / total_applications) * 100 if total_applications > 0 else 0
        acceptance_rate = (accepted_count / validated_count) * 100 if validated_count > 0 else 0
        enrollment_rate = (enrolled_count / accepted_count) * 100 if accepted_count > 0 else 0
        rejection_rate = (rejected_count / total_applications) * 100 if total_applications > 0 else 0
        
        # Prepare and return statistics
        return {
            'total_applications': total_applications,
            'status_distribution': {status: count for status, count in status_counts},
            'avg_processing_days': avg_processing_time,
            'conversion_rates': {
                'validation_rate': validation_rate,
                'acceptance_rate': acceptance_rate,
                'enrollment_rate': enrollment_rate,
                'rejection_rate': rejection_rate
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns statistics about document submission and validation.
# 
# Args:
#     db (Session): The database session.
#     student_id (Optional[int]): Filter by student ID.
#     start_date (Optional[date]): Filter by start date.
#     end_date (Optional[date]): Filter by end date.
# 
# Returns:
#     Dict: Document statistics.

@cache_json_with_params(
    namespace="stats", 
    prefix="document_stats", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_document_statistics(
    db: Session, 
    student_id: Optional[int] = None,
    start_date: Optional[date] = None, 
    end_date: Optional[date] = None
):
    try:
        # Base query for student documents
        query = db.query(StudentDocumentProvided)
        
        # Apply filters if provided
        if student_id:
            query = query.filter(StudentDocumentProvided.student_id == student_id)
        
        if start_date:
            query = query.filter(StudentDocumentProvided.created_at >= start_date)
            
        if end_date:
            query = query.filter(StudentDocumentProvided.created_at <= end_date)
        
        # Get total documents count
        total_documents = query.count()
        
        # Get documents by status
        status_counts = db.query(StudentDocumentProvided.status, func.count(StudentDocumentProvided.id).label('count'))\
                         .filter(query.whereclause)\
                         .group_by(StudentDocumentProvided.status)\
                         .all()
        
        # Get document types distribution
        document_type_counts = db.query(StudentDocumentProvided.document_type, 
                                      func.count(StudentDocumentProvided.id).label('count'))\
                               .filter(query.whereclause)\
                               .group_by(StudentDocumentProvided.document_type)\
                               .all()
        
        # Get average validation time (from creation to validation)
        avg_validation_time = db.query(
            func.avg(
                func.extract('epoch', StudentDocumentProvided.updated_at - StudentDocumentProvided.created_at) / 86400
            ).label('avg_days')
        ).filter(
            query.whereclause,
            StudentDocumentProvided.validated_by_id.isnot(None)
        ).scalar()
        
        # Get rejection reasons distribution
        rejection_reasons = db.query(StudentDocumentProvided.rejection_reason_id, 
                                   func.count(StudentDocumentProvided.id).label('count'))\
                            .filter(query.whereclause, StudentDocumentProvided.rejection_reason_id.isnot(None))\
                            .group_by(StudentDocumentProvided.rejection_reason_id)\
                            .all()
        
        # Prepare and return statistics
        return {
            'total_documents': total_documents,
            'status_distribution': {status: count for status, count in status_counts},
            'document_type_distribution': {doc_type: count for doc_type, count in document_type_counts},
            'avg_validation_days': avg_validation_time,
            'rejection_reasons': {reason_id: count for reason_id, count in rejection_reasons}
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns statistics about payments and financial transactions.
# 
# Args:
#     db (Session): The database session.
#     student_id (Optional[int]): Filter by student ID.
#     fee_id (Optional[int]): Filter by fee ID.
#     start_date (Optional[date]): Filter by start date.
#     end_date (Optional[date]): Filter by end date.
# 
# Returns:
#     Dict: Payment statistics.

@cache_json_with_params(
    namespace="stats", 
    prefix="payment_stats", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_payment_statistics(
    db: Session, 
    student_id: Optional[int] = None,
    fee_id: Optional[int] = None,
    start_date: Optional[date] = None, 
    end_date: Optional[date] = None
):
    try:
        from app.models.v1.payment import Payment
        from app.models.v1.fee import Fee
        
        # Base query for payments
        query = db.query(Payment)
        
        # Apply filters if provided
        if student_id:
            query = query.filter(Payment.student_id == student_id)
            
        if fee_id:
            query = query.filter(Payment.fee_id == fee_id)
        
        if start_date:
            query = query.filter(Payment.date >= start_date)
            
        if end_date:
            query = query.filter(Payment.date <= end_date)
        
        # Get total payments count and amount
        total_payments = query.count()
        total_amount = db.query(func.sum(Payment.amount)).filter(query.whereclause).scalar() or 0
        
        # Get payments by status
        status_counts = db.query(Payment.status, func.count(Payment.id).label('count'), 
                               func.sum(Payment.amount).label('total'))\
                         .filter(query.whereclause)\
                         .group_by(Payment.status)\
                         .all()
        
        # Get payments by method
        method_counts = db.query(Payment.payment_method, func.count(Payment.id).label('count'), 
                              func.sum(Payment.amount).label('total'))\
                        .filter(query.whereclause)\
                        .group_by(Payment.payment_method)\
                        .all()
        
        # Get payments by fee type
        fee_type_counts = db.query(Fee.category, func.count(Payment.id).label('count'), 
                                func.sum(Payment.amount).label('total'))\
                          .join(Fee, Payment.fee_id == Fee.id)\
                          .filter(query.whereclause)\
                          .group_by(Fee.category)\
                          .all()
        
        # Get payments trend by month
        payment_trends = db.query(
            func.date_trunc('month', Payment.date).label('month'),
            func.count(Payment.id).label('count'),
            func.sum(Payment.amount).label('total')
        ).filter(query.whereclause)\
         .group_by('month')\
         .order_by('month')\
         .all()
        
        # Prepare and return statistics
        return {
            'total_payments': total_payments,
            'total_amount': total_amount,
            'status_distribution': {
                status: {'count': count, 'amount': total} 
                for status, count, total in status_counts
            },
            'method_distribution': {
                method: {'count': count, 'amount': total} 
                for method, count, total in method_counts
            },
            'fee_type_distribution': {
                category: {'count': count, 'amount': total} 
                for category, count, total in fee_type_counts
            },
            'monthly_trends': {
                trend[0].strftime('%Y-%m') if trend[0] else None: {'count': trend[1], 'amount': trend[2]} 
                for trend in payment_trends
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns statistics about schools, school sites, and their performance.
# 
# Args:
#     db (Session): The database session.
#     school_id (Optional[int]): Filter by school ID.
#     country_id (Optional[int]): Filter by country ID.
# 
# Returns:
#     Dict: School statistics.

@cache_json_with_params(
    namespace="stats", 
    prefix="school_stats", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_school_statistics(
    db: Session, 
    school_id: Optional[int] = None, 
    country_id: Optional[int] = None
):
    try:
        from app.models.v1.school import School
        
        # Base query for schools
        query = db.query(SchoolSiteModel)
        
        # Apply filters if provided
        if school_id:
            query = query.filter(SchoolSiteModel.school_id == school_id)
            
        if country_id:
            query = query.filter(SchoolSiteModel.country_id == country_id)
        
        # Get total schools and school sites count
        if school_id or country_id:
            total_schools = db.query(func.count(School.id.distinct())).join(SchoolSiteModel).filter(query.whereclause).scalar() or 0
        else:
            total_schools = db.query(func.count(School.id.distinct())).join(SchoolSiteModel).scalar() or 0
            
        total_school_sites = query.count()
        
        # Get school sites by country
        country_counts = db.query(CountryModel.name, func.count(SchoolSiteModel.id).label('count'))\
                         .join(SchoolSiteModel, SchoolSiteModel.country_id == CountryModel.id)\
                         .filter(query.whereclause)\
                         .group_by(CountryModel.name)\
                         .all()
        
        # Get average ratings for school sites
        avg_ratings = db.query(SchoolSiteModel.id, SchoolSiteModel.name, SchoolSiteModel.average_rating)\
                      .filter(query.whereclause)\
                      .all()
        
        # Get number of programs offered by each school site
        program_counts = db.query(SchoolSiteModel.id, SchoolSiteModel.name, 
                               func.count(FiliereSchoolSiteSessionModel.id).label('program_count'))\
                        .outerjoin(FiliereSchoolSiteSessionModel, 
                                 FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                        .filter(query.whereclause)\
                        .group_by(SchoolSiteModel.id, SchoolSiteModel.name)\
                        .all()
        
        # Get number of applications for each school site
        application_counts = db.query(SchoolSiteModel.id, SchoolSiteModel.name, 
                                   func.count(StudentFiliereModel.id).label('application_count'))\
                            .join(FiliereSchoolSiteSessionModel, 
                                 FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                            .join(StudentFiliereModel, 
                                 StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                            .filter(query.whereclause)\
                            .group_by(SchoolSiteModel.id, SchoolSiteModel.name)\
                            .all()
        
        # Prepare and return statistics
        return {
            'total_schools': total_schools,
            'total_school_sites': total_school_sites,
            'country_distribution': {country: count for country, count in country_counts},
            'school_site_ratings': {
                f"{site_id}-{name}": rating for site_id, name, rating in avg_ratings
            },
            'programs_by_school_site': {
                f"{site_id}-{name}": count for site_id, name, count in program_counts
            },
            'applications_by_school_site': {
                f"{site_id}-{name}": count for site_id, name, count in application_counts
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns statistics about user activity and system usage.
# 
# Args:
#     db (Session): The database session.
#     role_id (Optional[int]): Filter by role ID.
#     start_date (Optional[date]): Filter by start date.
#     end_date (Optional[date]): Filter by end date.
# 
# Returns:
#     Dict: User activity statistics.

@cache_json_with_params(
    namespace="stats", 
    prefix="user_activity", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_user_activity_statistics(
    db: Session, 
    role_id: Optional[int] = None,
    start_date: Optional[date] = None, 
    end_date: Optional[date] = None
):
    try:
        from app.models.v1.user import User
        from app.models.v1.action_history import ActionHistory
        from app.models.v1.role import Role
        from app.models.v1.user_role import user_roles
        
        # Base query for action history
        query = db.query(ActionHistory)
        
        # Apply filters if provided
        if role_id:
            query = query.join(User, ActionHistory.user_id == User.id)\
                       .join(user_roles, User.id == user_roles.c.user_id)\
                       .filter(user_roles.c.role_id == role_id)
        
        if start_date:
            query = query.filter(ActionHistory.created_at >= start_date)
            
        if end_date:
            query = query.filter(ActionHistory.created_at <= end_date)
        
        # Get total actions count
        total_actions = query.count()
        
        # Get actions by type
        action_type_counts = db.query(ActionHistory.action_type, func.count(ActionHistory.id).label('count'))\
                             .filter(query.whereclause)\
                             .group_by(ActionHistory.action_type)\
                             .all()
        
        # Get actions by entity
        entity_counts = db.query(ActionHistory.entity, func.count(ActionHistory.id).label('count'))\
                        .filter(query.whereclause)\
                        .group_by(ActionHistory.entity)\
                        .all()
        
        # Get most active users
        active_users = db.query(User.id, User.first_name, User.last_name, 
                              func.count(ActionHistory.id).label('action_count'))\
                       .join(ActionHistory, ActionHistory.user_id == User.id)\
                       .filter(query.whereclause)\
                       .group_by(User.id, User.first_name, User.last_name)\
                       .order_by(func.count(ActionHistory.id).desc())\
                       .limit(10)\
                       .all()
        
        # Get activity trend by day
        activity_trends = db.query(
            func.date_trunc('day', ActionHistory.created_at).label('day'),
            func.count(ActionHistory.id).label('count')
        ).filter(query.whereclause)\
         .group_by('day')\
         .order_by('day')\
         .all()
        
        # Get user count by role
        role_user_counts = db.query(Role.category_permission_id, func.count(User.id.distinct()).label('user_count'))\
                          .join(user_roles, Role.id == user_roles.c.role_id)\
                          .join(User, user_roles.c.user_id == User.id)\
                          .group_by(Role.category_permission_id)\
                          .all()
        
        # Prepare and return statistics
        return {
            'total_actions': total_actions,
            'action_type_distribution': {action_type: count for action_type, count in action_type_counts},
            'entity_distribution': {entity: count for entity, count in entity_counts},
            'most_active_users': [
                {'id': user_id, 'name': f"{first_name} {last_name}", 'action_count': count}
                for user_id, first_name, last_name, count in active_users
            ],
            'daily_activity_trends': {
                trend[0].strftime('%Y-%m-%d') if trend[0] else None: trend[1] 
                for trend in activity_trends
            },
            'users_by_role': {category: count for category, count in role_user_counts}
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns comprehensive dashboard statistics for different user roles.
# 
# Args:
#     db (Session): The database session.
#     role_type (str): The type of role ('admin', 'school', 'agent').
#     user_id (Optional[int]): The ID of the user requesting the dashboard.
# 
# Returns:
#     Dict: Dashboard statistics tailored to the user's role.
@cache_json_with_params(
    namespace="stats", 
    prefix="dashboard_stats", 
    expire=60*30, 
    ignore_params=["db"], 
    extras=["user:id"]
)
def get_dashboard_statistics(
    db: Session, 
    user: User
):
    try:
        stats = {}
        user_id = user.id
        
        # Common statistics for all roles
        stats['total_students'] = get_total_student_count(db)
        stats['gender_distribution'] = get_student_count_by_gender(db)
        
        HeightRoleType = None
        hierarchy_level = 100
        for role in user.roles:
            if hierarchy_level > role.category_permission.hierarchy_level:
                HeightRoleType = role.category_permission_id
        # Role-specific statistics
        if HeightRoleType == PermissionsCategoryEnum.TLS_ADMIN:
            # Admin sees system-wide statistics
            stats['total_schools'] = db.query(func.count(SchoolSiteModel.school_id.distinct())).scalar() or 0
            stats['total_school_sites'] = db.query(func.count(SchoolSiteModel.id)).scalar() or 0
            stats['total_programs'] = db.query(func.count(FiliereModel.id)).scalar() or 0
            stats['total_applications'] = db.query(func.count(StudentFiliereModel.id)).scalar() or 0
            
            # Registration statistics
            stats['registration_requests'] = {
                'total': get_total_registration_requests(db),
                'approved': get_total_approved_registration_requests(db),
                'rejected': get_total_rejected_registration_requests(db),
                'pending': get_total_pending_registration_requests(db)
            }
            
            # Monthly trends
            stats['monthly_trends'] = get_registration_count_by_period(db, 'monthly')
            
            # School site performance
            stats['school_site_stats'] = get_registered_student_count_by_school_site(db)
            
        elif HeightRoleType == PermissionsCategoryEnum.SCHOOL_ADMIN:
            # School admin sees statistics for their school only
            if not user_id:
                raise HTTPException(status_code=400, detail="User ID is required for school role")
                
            # Get the school ID for this user
            from app.models.v1.user import User
            user = db.query(User).filter(User.id == user_id).first()
            if not user or not user.school_id:
                raise HTTPException(status_code=404, detail="School not found for this user")
                
            school_id = user.school_id
            
            # School-specific statistics
            stats['school_sites'] = db.query(func.count(SchoolSiteModel.id))\
                                   .filter(SchoolSiteModel.school_id == school_id)\
                                   .scalar() or 0
                                   
            stats['programs_offered'] = db.query(func.count(FiliereSchoolSiteSessionModel.id))\
                                      .join(SchoolSiteModel, 
                                           FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                                      .filter(SchoolSiteModel.school_id == school_id)\
                                      .scalar() or 0
                                      
            stats['applications'] = db.query(func.count(StudentFiliereModel.id))\
                                  .join(FiliereSchoolSiteSessionModel, 
                                       StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                                  .join(SchoolSiteModel, 
                                       FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                                  .filter(SchoolSiteModel.school_id == school_id)\
                                  .scalar() or 0
                                  
            # Application status distribution
            status_counts = db.query(StudentFiliereModel.status, func.count(StudentFiliereModel.id).label('count'))\
                             .join(FiliereSchoolSiteSessionModel, 
                                  StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                             .join(SchoolSiteModel, 
                                  FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                             .filter(SchoolSiteModel.school_id == school_id)\
                             .group_by(StudentFiliereModel.status)\
                             .all()
                             
            stats['application_status'] = {status: count for status, count in status_counts}
            
            # Program popularity
            program_popularity = db.query(FiliereModel.name, func.count(StudentFiliereModel.id).label('count'))\
                                .join(FiliereSchoolSiteSessionModel, 
                                     FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id)\
                                .join(StudentFiliereModel, 
                                     StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                                .join(SchoolSiteModel, 
                                     FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                                .filter(SchoolSiteModel.school_id == school_id)\
                                .group_by(FiliereModel.name)\
                                .order_by(func.count(StudentFiliereModel.id).desc())\
                                .limit(5)\
                                .all()
                                
            stats['popular_programs'] = {program: count for program, count in program_popularity}
            
            # Documents statistics for this school
            document_status = db.query(StudentDocumentProvided.status, 
                                     func.count(StudentDocumentProvided.id).label('count'))\
                              .join(StudentModel, 
                                   StudentDocumentProvided.student_id == StudentModel.id)\
                              .join(StudentFiliereModel, 
                                   StudentFiliereModel.student_id == StudentModel.id)\
                              .join(FiliereSchoolSiteSessionModel, 
                                   StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                              .join(SchoolSiteModel, 
                                   FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                              .filter(SchoolSiteModel.school_id == school_id)\
                              .group_by(StudentDocumentProvided.status)\
                              .all()
                              
            stats['document_status'] = {status: count for status, count in document_status}
            
            # Student demographics for this school
            gender_distribution = db.query(StudentModel.gender, func.count(StudentModel.id).label('count'))\
                                 .join(StudentFiliereModel, 
                                      StudentFiliereModel.student_id == StudentModel.id)\
                                 .join(FiliereSchoolSiteSessionModel, 
                                      StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                                 .join(SchoolSiteModel, 
                                      FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                                 .filter(SchoolSiteModel.school_id == school_id)\
                                 .group_by(StudentModel.gender)\
                                 .all()
                                 
            stats['gender_distribution'] = {gender: count for gender, count in gender_distribution}
            
            # Country distribution of students for this school
            country_distribution = db.query(CountryModel.name, func.count(StudentModel.id).label('count'))\
                                  .join(StudentModel, 
                                       StudentModel.country_id == CountryModel.id)\
                                  .join(StudentFiliereModel, 
                                       StudentFiliereModel.student_id == StudentModel.id)\
                                  .join(FiliereSchoolSiteSessionModel, 
                                       StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                                  .join(SchoolSiteModel, 
                                       FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                                  .filter(SchoolSiteModel.school_id == school_id)\
                                  .group_by(CountryModel.name)\
                                  .all()
                                  
            stats['country_distribution'] = {country: count for country, count in country_distribution}
            
            # Education level distribution
            education_level_distribution = db.query(StudentModel.education_level, func.count(StudentModel.id).label('count'))\
                                         .join(StudentFiliereModel, 
                                              StudentFiliereModel.student_id == StudentModel.id)\
                                         .join(FiliereSchoolSiteSessionModel, 
                                              StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                                         .join(SchoolSiteModel, 
                                              FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                                         .filter(SchoolSiteModel.school_id == school_id)\
                                         .group_by(StudentModel.education_level)\
                                         .all()
                                         
            stats['education_level_distribution'] = {level: count for level, count in education_level_distribution}
            
            # Monthly application trends for this school
            monthly_trends = db.query(
                func.date_trunc('month', StudentFiliereModel.created_at).label('month'),
                func.count(StudentFiliereModel.id).label('count')
            ).join(FiliereSchoolSiteSessionModel, 
                   StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
             .join(SchoolSiteModel, 
                   FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
             .filter(SchoolSiteModel.school_id == school_id)\
             .group_by('month')\
             .order_by('month')\
             .all()
             
            stats['monthly_application_trends'] = {
                trend[0].strftime('%Y-%m') if trend[0] else None: trend[1] 
                for trend in monthly_trends
            }
            
            # Payment statistics for this school
            from app.models.v1.payment import Payment
            from app.models.v1.fee import Fee
            
            payment_stats = db.query(
                func.sum(Payment.amount).label('total_amount'),
                func.count(Payment.id).label('total_count')
            ).join(StudentModel, 
                   Payment.student_id == StudentModel.id)\
             .join(StudentFiliereModel, 
                   StudentFiliereModel.student_id == StudentModel.id)\
             .join(FiliereSchoolSiteSessionModel, 
                   StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
             .join(SchoolSiteModel, 
                   FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
             .filter(SchoolSiteModel.school_id == school_id)\
             .first()
             
            stats['payments'] = {
                'total_amount': payment_stats.total_amount if payment_stats.total_amount else 0,
                'total_count': payment_stats.total_count if payment_stats.total_count else 0
            }
            
            # Payment status distribution
            payment_status = db.query(Payment.status, 
                                    func.count(Payment.id).label('count'),
                                    func.sum(Payment.amount).label('amount'))\
                             .join(StudentModel, 
                                  Payment.student_id == StudentModel.id)\
                             .join(StudentFiliereModel, 
                                  StudentFiliereModel.student_id == StudentModel.id)\
                             .join(FiliereSchoolSiteSessionModel, 
                                  StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                             .join(SchoolSiteModel, 
                                  FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id)\
                             .filter(SchoolSiteModel.school_id == school_id)\
                             .group_by(Payment.status)\
                             .all()
                             
            stats['payment_status'] = {
                status: {'count': count, 'amount': amount} 
                for status, count, amount in payment_status
            }
            
        elif HeightRoleType == PermissionsCategoryEnum.TLS_AGENT:
            # Agent sees statistics for students they manage
            if not user_id:
                raise HTTPException(status_code=400, detail="User ID is required for agent role")
                
            # Students created by this agent
            stats['managed_students'] = db.query(func.count(StudentModel.id))\
                                       .filter(StudentModel.created_by_id == user_id)\
                                       .scalar() or 0
                                       
            # Applications managed by this agent
            stats['managed_applications'] = db.query(func.count(StudentFiliereModel.id))\
                                          .join(StudentModel, 
                                               StudentFiliereModel.student_id == StudentModel.id)\
                                          .filter(StudentModel.created_by_id == user_id)\
                                          .scalar() or 0
                                          
            # Application status distribution
            status_counts = db.query(StudentFiliereModel.status, func.count(StudentFiliereModel.id).label('count'))\
                             .join(StudentModel, 
                                  StudentFiliereModel.student_id == StudentModel.id)\
                             .filter(StudentModel.created_by_id == user_id)\
                             .group_by(StudentFiliereModel.status)\
                             .all()
                             
            stats['application_status'] = {status: count for status, count in status_counts}
            
            # Documents validation status
            document_status = db.query(StudentDocumentProvided.status, 
                                     func.count(StudentDocumentProvided.id).label('count'))\
                              .join(StudentModel, 
                                   StudentDocumentProvided.student_id == StudentModel.id)\
                              .filter(StudentModel.created_by_id == user_id)\
                              .group_by(StudentDocumentProvided.status)\
                              .all()
                              
            stats['document_status'] = {status: count for status, count in document_status}
        
        return stats
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns yearly revenue breakdown statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
#     year (Optional[int]): Current year to compare with previous.
# 
# Returns:
#     Dict: Yearly revenue breakdown statistics.
@cache_json_with_params(
    namespace="stats", 
    prefix="yearly_breakup", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_yearly_breakup_statistics(
    db: Session, 
    year: Optional[int] = None
):
    try:
        from app.models.v1.payment import Payment
        from datetime import datetime
        
        # Use current year if not specified
        if not year:
            year = datetime.now().year
        
        # Get total revenue for current year
        current_year_revenue = db.query(func.sum(Payment.amount))\
                              .filter(func.extract('year', Payment.date) == year)\
                              .scalar() or 0
        
        # Get total revenue for previous year
        previous_year_revenue = db.query(func.sum(Payment.amount))\
                               .filter(func.extract('year', Payment.date) == year - 1)\
                               .scalar() or 0
        
        # Get total revenue for all other years
        other_years_revenue = db.query(func.sum(Payment.amount))\
                             .filter(func.extract('year', Payment.date) < year - 1)\
                             .scalar() or 0
        
        # Calculate growth percentage compared to previous year
        growth_percentage = 0
        if previous_year_revenue > 0:
            growth_percentage = round(((current_year_revenue - previous_year_revenue) / previous_year_revenue) * 100)
        
        # Convert to integers for cleaner display
        current_year_percentage = round((current_year_revenue / (current_year_revenue + previous_year_revenue + other_years_revenue)) * 100) if (current_year_revenue + previous_year_revenue + other_years_revenue) > 0 else 0
        previous_year_percentage = round((previous_year_revenue / (current_year_revenue + previous_year_revenue + other_years_revenue)) * 100) if (current_year_revenue + previous_year_revenue + other_years_revenue) > 0 else 0
        other_years_percentage = round((other_years_revenue / (current_year_revenue + previous_year_revenue + other_years_revenue)) * 100) if (current_year_revenue + previous_year_revenue + other_years_revenue) > 0 else 0
        
        return {
            "totalRevenue": int(current_year_revenue),
            "growthPercentage": growth_percentage,
            "chart": {
                "series": [current_year_percentage, previous_year_percentage, other_years_percentage],
                "labels": [str(year), str(year - 1), "Autres"]
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns monthly earnings statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
#     year (Optional[int]): Year to get monthly data for.
#     month (Optional[int]): Current month to compare with previous.
# 
# Returns:
#     Dict: Monthly earnings statistics.
@cache_json_with_params(
    namespace="stats", 
    prefix="monthly_earnings", 
    expire=60*30, 
    ignore_params=["db"]
)
def get_monthly_earnings_statistics(
    db: Session, 
    year: Optional[int] = None, 
    month: Optional[int] = None
):
    try:
        print("get_monthly_earnings_statistics not cached")
        from app.models.v1.payment import Payment
        from datetime import datetime
        
        # Use current year and month if not specified
        if not year or not month:
            now = datetime.now()
            year = year or now.year
            month = month or now.month
        
        # Get monthly earnings for current month
        current_month_earnings = db.query(func.sum(Payment.amount))\
                                .filter(
                                    func.extract('year', Payment.date) == year,
                                    func.extract('month', Payment.date) == month
                                )\
                                .scalar() or 0
        
        # Get monthly earnings for previous month
        previous_month = month - 1 if month > 1 else 12
        previous_month_year = year if month > 1 else year - 1
        
        previous_month_earnings = db.query(func.sum(Payment.amount))\
                                 .filter(
                                     func.extract('year', Payment.date) == previous_month_year,
                                     func.extract('month', Payment.date) == previous_month
                                 )\
                                 .scalar() or 0
        
        # Calculate growth percentage
        growth_percentage = 0
        if previous_month_earnings > 0:
            growth_percentage = round(((current_month_earnings - previous_month_earnings) / previous_month_earnings) * 100)
        
        # Get monthly data for the last 7 months
        monthly_data = []
        for i in range(7):
            target_month = month - i
            target_year = year
            
            while target_month <= 0:
                target_month += 12
                target_year -= 1
                
            month_earnings = db.query(func.sum(Payment.amount))\
                            .filter(
                                func.extract('year', Payment.date) == target_year,
                                func.extract('month', Payment.date) == target_month
                            )\
                            .scalar() or 0
            
            monthly_data.insert(0, int(month_earnings))
        
        return {
            "monthlyEarnings": int(current_month_earnings),
            "growthPercentage": growth_percentage,
            "chart": {
                "type": "area",
                "series": monthly_data
            },
            "action": {
                "icon": "IconCurrencyDollar"
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns profit by country statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: Profit by country statistics.
@cache_json(
    namespace="stats", 
    prefix="profit_by_country", 
    expire=60*30
)
def get_profit_by_country_statistics(
    db: Session
):
    try:
        from app.models.v1.payment import Payment
        from datetime import datetime, timedelta
        
        # Get current date and 6 months ago date
        now = datetime.now()
        six_months_ago = now - timedelta(days=180)
        
        # Get top countries by payment amount
        top_countries = db.query(
            CountryModel.name,
            func.sum(Payment.amount).label('total_amount')
        ).join(
            SchoolSiteModel,
            SchoolSiteModel.country_id == CountryModel.id
        ).join(
            FiliereSchoolSiteSessionModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).join(
            StudentFiliereModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            StudentModel,
            StudentFiliereModel.student_id == StudentModel.id
        ).join(
            Payment,
            Payment.student_id == StudentModel.id
        ).group_by(
            CountryModel.name
        ).order_by(
            func.sum(Payment.amount).desc()
        ).limit(5).all()
        
        # Get monthly profit for last 6 months
        monthly_profit = []
        categories = []
        
        for i in range(6):
            target_month = now.month - i
            target_year = now.year
            
            while target_month <= 0:
                target_month += 12
                target_year -= 1
            
            month_name = datetime(target_year, target_month, 1).strftime('%b')
            categories.insert(0, month_name)
            
            month_profit = db.query(func.sum(Payment.amount))\
                           .filter(
                               func.extract('year', Payment.date) == target_year,
                               func.extract('month', Payment.date) == target_month
                           )\
                           .scalar() or 0
            
            monthly_profit.insert(0, int(month_profit / 1000))  # Convert to thousands for better display
        
        return {
            "title": "Profit",
            "subtitle": "Based on countries",
            "countries": [
                {"name": country, "amount": int(amount)} for country, amount in top_countries
            ],
            "chart": {
                "type": "bar",
                "series": monthly_profit,
                "categories": categories
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns school statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: School statistics.
@cache_json(
    namespace="stats", 
    prefix="school_dashboard", 
    expire=60*30
)
def get_school_dashboard_statistics(
    db: Session
):
    try:
        from datetime import datetime, timedelta
        
        # Get total number of schools
        total_schools = db.query(func.count(SchoolSiteModel.school_id.distinct())).scalar() or 0
        
        # Get number of schools from previous month
        now = datetime.now()
        one_month_ago = now - timedelta(days=30)
        
        previous_month_schools = db.query(func.count(SchoolSiteModel.school_id.distinct()))\
                                .filter(SchoolSiteModel.created_at < one_month_ago)\
                                .scalar() or 0
        
        # Calculate growth percentage
        growth_percentage = 0
        if previous_month_schools > 0:
            growth_percentage = round(((total_schools - previous_month_schools) / previous_month_schools) * 100)
        
        # Get monthly school counts for chart
        monthly_data = []
        for i in range(6):
            target_date = now - timedelta(days=30 * i)
            
            month_schools = db.query(func.count(SchoolSiteModel.id))\
                            .filter(SchoolSiteModel.created_at <= target_date)\
                            .scalar() or 0
            
            monthly_data.insert(0, month_schools)
        return {
            "label": "Schools",
            "count": total_schools,
            "growthPercentage": growth_percentage,
            "chart": {
                "type": "area",
                "series": monthly_data
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns student statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: Student statistics.
@cache_json(
    namespace="stats", 
    prefix="student_dashboard", 
    expire=60*30
)
def get_student_dashboard_statistics(
    db: Session
):
    try:
        from datetime import datetime, timedelta
        
        # Get total number of students
        total_students = db.query(func.count(StudentModel.id)).scalar() or 0
        
        # Get number of students from previous month
        now = datetime.now()
        one_month_ago = now - timedelta(days=30)
        
        previous_month_students = db.query(func.count(StudentModel.id))\
                                 .filter(StudentModel.created_at < one_month_ago)\
                                 .scalar() or 0
        
        # Calculate growth percentage
        growth_percentage = 0
        if previous_month_students > 0:
            growth_percentage = round(((total_students - previous_month_students) / previous_month_students) * 100)
        
        # Get monthly student counts for chart
        monthly_data = []
        for i in range(9):
            target_date = now - timedelta(days=30 * i)
            previous_target_date = now - timedelta(days=30 * (i + 1))
            
            month_students = db.query(func.count(StudentModel.id))\
                             .filter(
                                 StudentModel.created_at <= target_date,
                                 StudentModel.created_at > previous_target_date
                             )\
                             .scalar() or 0
            
            monthly_data.insert(0, month_students)
        
        return {
            "label": "Students",
            "count": total_students,
            "growthPercentage": growth_percentage,
            "chart": {
                "type": "bar",
                "series": monthly_data
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns all dashboard statistics in one call.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: All dashboard statistics.
@cache_json(
    namespace="stats", 
    prefix="all_dashboard", 
    expire=60*30
)
def get_all_dashboard_statistics(
    db: Session
):
    try:
        return {
            "yearlyBreakup": get_yearly_breakup_statistics(db),
            "monthlyEarnings": get_monthly_earnings_statistics(db),
            "employeeSalary": get_profit_by_country_statistics(db),
            "customers": get_school_dashboard_statistics(db),
            "projects": get_student_dashboard_statistics(db)
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
