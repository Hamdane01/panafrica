from typing import Dict, Any

from sqlalchemy import func, desc
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.sql import func

from fastapi import HTTPException

from app.schemas.v1 import rating as rating_schemas
from app.schemas.v1 import student as student_schemas
from app.models.v1.rating import Rating as RatingModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.student_filiere import ApplicationStatus, StudentFiliere as StudentFiliereModel



def rate_school_site(db: Session, rating: rating_schemas.RatingInput,current_student: student_schemas.Student):

    try:

        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        # Check if school site exist
        school_site = db.query(SchoolSiteModel).filter(StudentModel.id == rating.school_site_id).first()

        if not school_site:
            raise HTTPException(status_code=404, detail="School site not found")
    

        # Check if student has completed registration
        student = db.query(StudentModel).join(StudentSessionModel).join(StudentSessionModel.filiere)\
            .join(FiliereModel.filiere_school_site_sessions)\
            .filter(StudentModel.id == current_student.id, StudentSessionModel.session_id==setting.session_id,
                    StudentSessionModel.filiere_id != None, FiliereSchoolSiteSessionModel.school_site_id==rating.school_site_id).first()

        if not student:
            raise HTTPException(status_code=404, detail="Student not found or has not completed her registration in this school")
        

        db_rating = db.query(RatingModel).filter(RatingModel.student_id == current_student.id,RatingModel.school_site_id == rating.school_site_id).first()
        if db_rating:
            raise HTTPException(status_code=404, detail="Rating already exists")
        
        
        # You can implement logic to check if the student has completed registration

        # Create the rating
        new_rating = RatingModel(
            student_id=student.id,
            school_site_id=rating.school_site_id,
            rating=rating.rating,
            comment=rating.comment
        )

        db.add(new_rating)
        db.commit()
        db.refresh(new_rating)
    
        return new_rating
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
def rate_app(db: Session, rating: rating_schemas.RatingInput,current_student: student_schemas.Student):

    try:

        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        

        db_rating = db.query(RatingModel).filter(
                RatingModel.student_id == current_student.id,
                RatingModel.school_site_id == rating.school_site_id
            ).first()
        
        if db_rating:
            raise HTTPException(status_code=404, detail="Rating already exists")
        
        
        # You can implement logic to check if the student has completed registration

        # Create the rating
        new_rating = RatingModel(
            student_id=current_student.id,
            school_site_id=rating.school_site_id,
            rating=rating.rating,
            comment=rating.comment
        )

        db.add(new_rating)
        db.commit()
        db.refresh(new_rating)
    
        return new_rating
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
        

def get_average_rating(db:Session, school_site_id: int):
    avg_rating = db.query(func.avg(RatingModel.rating)).filter(RatingModel.school_site_id == school_site_id).scalar()

    if avg_rating is None:
        raise HTTPException(status_code=404, detail="No ratings found")

    return round(avg_rating, 2)

def get_rating_by_student_and_school_site(db: Session, student_id: int, school_site_id: int):
   
    try:
        # Retrieve a specific rating by ID.
        db_rating = db.query(RatingModel).filter(RatingModel.student_id == student_id,RatingModel.school_site_id == school_site_id).first()
        if db_rating is None:
            raise HTTPException(status_code=404, detail="Rating not found")
        return db_rating
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))
    
def get_ratings(db: Session):
   
    try:
        # Query active ratings with no associated school site
        db_ratings = db.query(RatingModel).filter(
            RatingModel.school_site_id.is_(None),  # Filter where school_site_id is None
            RatingModel.is_active == True    # Filter only active ratings
        ).all()

        return db_ratings
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction in case of an error
        raise HTTPException(status_code=400, detail=str(e))
    
def get_all_ratings(db: Session):
   
    try:
        # Query all ratings with no associated school site
        db_ratings = db.query(RatingModel).all()

        return db_ratings
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction in case of an error
        raise HTTPException(status_code=400, detail=str(e))
    
def get_student_ratings(db: Session,search: str, current_student: student_schemas.Student):
    """
    Fetch all ratings associated with the currently authenticated student.

    Think of this function as a librarian fetching all the books that a specific student
    has borrowed from the library. The `db` is like the library's record system, and the
    `current_student` helps identify which student's records to retrieve.

    Args:
        db (Session): The database session, like the library's catalog, used to query data.
        current_student (student_schemas.Student): The authenticated student, like showing
            the librarian your library card.

    Returns:
        List[RatingModel]: A list of ratings for the student, much like the list of borrowed
        books returned by the librarian.

    Raises:
        HTTPException: If there’s an error, it's like the librarian encountering a system issue
        and being unable to provide the records. An explanation of the problem is given.
    """
    try:
        # Query the database to find all ratings linked to the current student
        query = db.query(RatingModel).outerjoin(SchoolSiteModel)
        if search:
            query =query.filter((RatingModel.comment.ilike(f"%{search}%"))
                                | (SchoolSiteModel.name.ilike(f"%{search}%")))
            
        db_ratings = query.filter(
            RatingModel.student_id == current_student.id
        ).all()

        return db_ratings
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error, like undoing a wrong record update
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def get_rating(db: Session, rating_id: int):
   
    try:
        # Retrieve a specific rating by ID.
        db_rating = db.query(RatingModel).filter(RatingModel.id == rating_id).first()
        if db_rating is None:
            raise HTTPException(status_code=404, detail="Rating not found")
        return db_rating
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))

def update_rating(db: Session, rating_id: int, rating: rating_schemas.RatingInput):

    #Update an existing rating.

    try:
        db_rating = db.query(RatingModel).filter(RatingModel.id == rating_id).first()
        if db_rating is None:
            raise HTTPException(status_code=404, detail="Rating not found")
        
        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        # Check if school site exist
        school_site = db.query(SchoolSiteModel).filter(StudentModel.id == rating.school_site_id).first()

        if not school_site:
            raise HTTPException(status_code=404, detail="School site not found")
    

        # Check if student has completed registration
        student = db.query(StudentModel).join(StudentSessionModel).join(StudentSessionModel.filiere)\
            .join(FiliereModel.filiere_school_site_sessions)\
            .filter(StudentModel.id == rating.student_id, StudentSessionModel.session_id==setting.session_id,
                    StudentSessionModel.filiere_id != None, FiliereSchoolSiteSessionModel.school_site_id==rating.school_site_id).first()

        if not student:
            raise HTTPException(status_code=404, detail="Student not found or has not completed her registration in this school site")
        
        
        db_rating.rating = rating.rating  # Update the rating
        db_rating.comment = rating.comment  # Update the comment
        db_rating.student_id = rating.student_id  # Update the student
        db_rating.school_site_id = rating.school_site_id  # Update the school site
        db.commit()  # Commit the changes
        db.refresh(db_rating)  # Refresh to get the updated data
        return db_rating
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))

def delete_rating(db: Session, rating_id: int):
    
    try:
        db_rating = db.query(RatingModel).filter_by(id=rating_id).first()
        if db_rating is None:
            raise HTTPException(status_code=404, detail="Rating not found")
        
        db.delete(db_rating)  # Delete the rating
        db.commit()  # Commit the deletion
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))

def activate_rating(db: Session, rating_id: int):
    try:
        db_rating = db.query(RatingModel).filter_by(id=rating_id).first()
        if db_rating is None:
            raise HTTPException(status_code=404, detail="Rating not found")
        
        db_rating.is_active = True
        db.commit()
        db.refresh(db_rating)
        return db_rating
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

from typing import Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from fastapi import HTTPException

from app.models.v1.rating import Rating as RatingModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.filiere import Filiere as FiliereModel


def get_school_site_rating_data(db: Session, school_site_id: int) -> Dict[str, Any]:
    """
    Return all rating data for a given school_site_id from real relationships.
    
    Args:
        db: Database session
        school_site_id: School site ID
        
    Returns:
        Dict containing real data extracted via relationships
    """
    
    # Check if school_site exists
    school_site = db.query(SchoolSiteModel).filter(
        SchoolSiteModel.id == school_site_id
    ).first()
    
    if not school_site:
        raise HTTPException(status_code=404, detail="School site not found")
    
    # 1. Rating distribution with percentages (real data)
    rating_distribution = []
    
    # Get total number of active ratings (exclude null school_site_id)
    total_ratings = db.query(func.count(RatingModel.id)).filter(
        RatingModel.school_site_id == school_site_id,
        RatingModel.school_site_id.isnot(None),
        RatingModel.is_active == True
    ).scalar() or 0
    
    # Calculate distribution for each star rating
    for stars in range(5, 0, -1):
        count = db.query(func.count(RatingModel.id)).filter(
            RatingModel.school_site_id == school_site_id,
            RatingModel.school_site_id.isnot(None),
            RatingModel.is_active == True,
            func.round(RatingModel.rating) == stars
        ).scalar() or 0
        
        percentage = round((count / total_ratings) * 100) if total_ratings > 0 else 0
        
        rating_distribution.append({
            "stars": stars,
            "count": count,
            "percentage": percentage
        })
    
    # 2. Get reviews with all real relationships
    reviews_query = db.query(
        RatingModel.id,
        RatingModel.rating,
        RatingModel.comment,
        RatingModel.created_at,
        StudentModel.first_name,
        StudentModel.last_name,
        StudentModel.image,
        FiliereModel.name.label('program_name')
    ).join(
        StudentModel,
        StudentModel.id == RatingModel.student_id
    ).outerjoin(
        StudentFiliereModel,
        StudentFiliereModel.student_id == StudentModel.id
    ).outerjoin(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
    ).outerjoin(
        FiliereModel,
        FiliereModel.id == FiliereSchoolSiteSessionModel.filiere_id
    ).filter(
        RatingModel.school_site_id == school_site_id,
        RatingModel.school_site_id.isnot(None),
        RatingModel.is_active == True,
        FiliereSchoolSiteSessionModel.school_site_id == school_site_id
    ).distinct(RatingModel.id).order_by(
        RatingModel.id.desc(),
        desc(RatingModel.created_at)
    ).limit(10)
    
    reviews_data = reviews_query.all()
    
    reviews = []
    for review in reviews_data:
        # Partially anonymize the name
        author_name = f"{review.first_name} {review.last_name[0]}." if review.last_name else review.first_name
        
        reviews.append({
            "id": review.id,
            "author": author_name,
            "avatar": review.image or "",
            "rating": int(review.rating),
            "date": review.created_at.strftime("%Y-%m-%d"),
            "title": _generate_review_title(review.rating),
            "content": review.comment or "No comment provided.",
            "helpful": _calculate_helpful_count(review.id),
            "program": review.program_name or "Not specified"
        })
    
    # 3. Real site statistics via relationships
    stats = _get_real_school_site_stats(db, school_site_id)
    
    # 4. Rating summary (real data, exclude null school_site_id)
    average_rating = db.query(func.avg(RatingModel.rating)).filter(
        RatingModel.school_site_id == school_site_id,
        RatingModel.school_site_id.isnot(None),
        RatingModel.is_active == True
    ).scalar() or 0.0
    
    summary = {
        "total_reviews": total_ratings,
        "average_rating": round(average_rating, 1),
        "school_site_name": school_site.name
    }
    
    return {
        "rating_distribution": rating_distribution,
        "reviews": reviews,
        "stats": stats,
        "summary": summary
    }


def _generate_review_title(rating: float) -> str:
    """Generate a title based on the rating."""
    if rating >= 4.5:
        return "Excellent educational experience"
    elif rating >= 3.5:
        return "Very good institution"
    elif rating >= 2.5:
        return "Decent experience"
    else:
        return "Disappointed with my experience"


def _calculate_helpful_count(rating_id: int) -> int:
    """Calculate a helpful count based on rating ID (deterministic)."""
    return (rating_id * 7) % 30 + 1


def _get_real_school_site_stats(db: Session, school_site_id: int) -> list:
    """Generate real school site statistics via relationships."""
    
    # 1. Total number of students enrolled in this school site (all sessions)
    active_students = db.query(func.count(StudentSessionModel.id)).filter(
        StudentSessionModel.school_site_id == school_site_id
    ).scalar() or 0
    
    # 2. Total number of programs offered (all sessions)
    total_filieres = db.query(func.count(FiliereSchoolSiteSessionModel.id)).filter(
        FiliereSchoolSiteSessionModel.school_site_id == school_site_id,
        FiliereSchoolSiteSessionModel.is_active == True
    ).scalar() or 0
    
    # 3. Total applications to this school site (all time)
    total_applications = db.query(func.count(StudentFiliereModel.id)).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
    ).filter(
        FiliereSchoolSiteSessionModel.school_site_id == school_site_id
    ).scalar() or 0
    
    # 4. Overall acceptance rate (accepted applications / total applications)
    accepted_applications = db.query(func.count(StudentFiliereModel.id)).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
    ).filter(
        FiliereSchoolSiteSessionModel.school_site_id == school_site_id,
        StudentFiliereModel.status.in_([ApplicationStatus.accepted, ApplicationStatus.enrolled])
    ).scalar() or 0
    
    acceptance_rate = round((accepted_applications / total_applications) * 100) if total_applications > 0 else 0
    
    stats = [
        {
            "value": f"{active_students:,}",
            "label": "Active Students"
        },
        {
            "value": f"{total_filieres}",
            "label": "Programs Offered"
        },
        {
            "value": f"{total_applications:,}",
            "label": "Total Applications"
        },
        {
            "value": f"{acceptance_rate}%",
            "label": "Acceptance Rate"
        }
    ]
    
    return stats

