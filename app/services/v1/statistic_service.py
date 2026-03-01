import locale

from sqlalchemy import String, func, case, extract, desc, select
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta
from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import Optional

# Models with consistent aliasing
from app.models.v1 import (
    FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel,
    StudentDocumentProvided as StudentDocumentProvidedModel,
    StudentEducationLevel as StudentEducationLevelModel,
    InformationRequest as InformationRequestModel,
    DocumentToProvide as DocumentToProvideModel,
    StudentCertificate as StudentCertificateModel,
    EducationLevel as EducationLevelModel,
    StudentFiliere as StudentFiliereModel,
    StudentSession as StudentSessionModel,
    Certificate as CertificateModel,
    SchoolSite as SchoolSiteModel,
    Interview as InterviewModel,
    Payment as PaymentModel,
    Session as SessionModel,
    Student as StudentModel,
    Country as CountryModel,
    Filiere as FiliereModel,
    School as SchoolModel,
    Rating as RatingModel,
    Domain as DomainModel,
    City as CityModel,
    User as UserModel,
    Fee as FeeModel,
    Motif as MotifModel
)
from app.schemas.v1.permission import PermissionsCategoryEnum
from app.schemas.v1 import user as user_schemas
from app.utils.helpers import user_has_role

# Enums
from app.models.v1 import (
    InformationRequestStatus,
    InformationRequestType,
    ApplicationStatus,
    InterviewStatus,
    PaymentStatus,
    PaymentMethod,
    Category,
    Status,
    Gender
)
from app.utils.cache_utils import cache_json, cache_json_with_params


#################################################
################### Statistics ##################
################### tls  admin ##################
#################################################

def get_student_distribution_by_country_for_school(db: Session, school_id: int):
    """
    Récupère la répartition des étudiants par pays d'origine pour un établissement spécifique.
    """
    
    # Requête pour obtenir le nombre d'étudiants par pays pour un établissement
    result = db.query(
        CountryModel.name.label('country_name'),
        func.min(CountryModel.country_iso).label('country_iso'),  # <= ICI on met MIN()
        func.count(StudentModel.id).label('student_count')
    ).join(
        StudentModel, StudentModel.country_id == CountryModel.id
    ).join(
        StudentFiliereModel, StudentFiliereModel.student_id == StudentModel.id
    ).join(
        FiliereSchoolSiteSessionModel, 
        FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
    ).join(
        SchoolSiteModel, 
        SchoolSiteModel.id == FiliereSchoolSiteSessionModel.school_site_id
    ).filter(
        SchoolSiteModel.school_id == school_id
    ).group_by(
        CountryModel.name
    ).order_by(
        func.count(StudentModel.id).desc()
    ).all()
    
    # Formater le résultat
    distribution = [{"country": r.country_name, "country_iso": r.country_iso, "count": r.student_count} for r in result]
    
    return distribution

def get_registration_statistics(db: Session, current_user:Optional[user_schemas.User]=None):
    """
    Récupère les statistiques des inscriptions par statut.
    """
    
    HeightRoleType = None
    hierarchy_level = 100
    for role in current_user.roles:
        if hierarchy_level > role.category_permission.hierarchy_level:
            HeightRoleType = role.category_permission_id
            
    query =db.query(StudentFiliereModel)
            
    if (
        HeightRoleType in {
            PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            PermissionsCategoryEnum.EMBASSY,
        }
        or (
            HeightRoleType == PermissionsCategoryEnum.MINISTRY
            and current_user.country.country_iso != 'MA'
        )
    ):
        query= query.join(StudentModel).filter(StudentModel.country_id==current_user.country_id)
    
    # Compter les inscriptions par statut
    stats = {
        "pending": query.filter(StudentFiliereModel.status == ApplicationStatus.pending).count(),
        "validated": query.filter(StudentFiliereModel.status == ApplicationStatus.validated).count(),
        "rejected": query.filter(
            (StudentFiliereModel.status == ApplicationStatus.rejected) | 
            (StudentFiliereModel.status == ApplicationStatus.rejected_registration)
        ).count(),
        "accepted": query.filter(StudentFiliereModel.status == ApplicationStatus.accepted).count(),
        "waitlisted": query.filter(StudentFiliereModel.status == ApplicationStatus.waitlisted).count(),
        "total": query.count(),
        "finalized": query.filter(StudentFiliereModel.status == ApplicationStatus.enrolled).count()
    }
    
    return stats

def get_student_distribution_by_country_overall(db: Session):
    """
    Récupère la répartition globale des étudiants par pays d'origine.
    """
    
    # Requête pour obtenir le nombre d'étudiants par pays
    result = db.query(
        CountryModel.name.label('country_name'),
        func.min(CountryModel.country_iso).label('country_iso'),  # <= ICI on met MIN()
        func.count(StudentModel.id).label('student_count')
    ).join(
        StudentModel, StudentModel.country_id == CountryModel.id
    ).group_by(
        CountryModel.name
    ).order_by(
        func.count(StudentModel.id).desc()
    ).all()
    
    # Formater le résultat
    distribution = [{"country": r.country_name, "country_iso": r.country_iso, "count": r.student_count} for r in result]
    
    return distribution

def get_total_registrations(db: Session, session_id: Optional[int] = None):
    """
    Récupère le nombre total d'inscriptions reçues, optionnellement filtré par session.
    """
    
    query = db.query(StudentFiliereModel)
    
    if session_id:
        query = query.join(
            FiliereSchoolSiteSessionModel,
            FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
        ).filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    return query.count()

def get_registrations_by_status(db: Session, session_id: Optional[int] = None):
    """
    Récupère le nombre d'inscriptions par statut, optionnellement filtré par session.
    """
    
    # Base de la requête
    base_query = db.query(
        StudentFiliereModel.status,
        func.count(StudentFiliereModel.id).label('count')
    )
    
    # Ajouter le filtre de session si nécessaire
    if session_id:
        base_query = base_query.join(
            FiliereSchoolSiteSessionModel,
            FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
        ).filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    # Grouper par statut
    result = base_query.group_by(StudentFiliereModel.status).all()
    
    # Formater le résultat
    status_counts = {status.value: 0 for status in ApplicationStatus}
    for status, count in result:
        status_counts[status.value] = count
    
    return status_counts

def get_enrolled_students_count(db: Session, session_id: Optional[int] = None):
    """
    Récupère le nombre d'étudiants qui ont finalisé leur inscription.
    """
    query = db.query(StudentFiliereModel).filter(StudentFiliereModel.status == ApplicationStatus.enrolled)
    
    if session_id:
        query = query.join(
            FiliereSchoolSiteSessionModel,
            FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
        ).filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    return query.count()

def get_distribution_by_program(db: Session, session_id: Optional[int] = None, current_user:Optional[user_schemas.User]=None):
    """
    Récupère la répartition des étudiants par filière/programme.
    """
    HeightRoleType = None
    hierarchy_level = 100
    for role in current_user.roles:
        if hierarchy_level > role.category_permission.hierarchy_level:
            HeightRoleType = role.category_permission_id
    
    # Requête pour obtenir le nombre d'étudiants par filière
    query = db.query(
        FiliereModel.name.label('program_name'),
        func.count(StudentFiliereModel.id).label('student_count')
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    )
            
    if (
        HeightRoleType in {
            PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            PermissionsCategoryEnum.EMBASSY,
        }
        or (
            HeightRoleType == PermissionsCategoryEnum.MINISTRY
            and current_user.country.country_iso != 'MA'
        )
    ):
        query= query.join(StudentModel).filter(StudentModel.country_id==current_user.country_id)
    
    if session_id:
        query = query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    result = query.group_by(FiliereModel.name).order_by(func.count(StudentFiliereModel.id).desc()).all()
    
    # Formater le résultat
    distribution = [{"program": r.program_name, "count": r.student_count} for r in result]
    
    return distribution

def get_registration_trends(db: Session, period: str = 'month'):
    """
    Récupère les tendances d'inscription sur une période donnée (jour, semaine, mois).
    """
    
    # Définir la date de début en fonction de la période
    if period == 'day':
        # Derniers 30 jours
        start_date = datetime.now() - timedelta(days=30)
        date_part = func.date(StudentFiliereModel.created_at)
        date_format = '%Y-%m-%d'
    elif period == 'week':
        # Dernières 12 semaines
        start_date = datetime.now() - timedelta(weeks=12)
        date_part = func.concat(
            extract('year', StudentFiliereModel.created_at), 
            '-W', 
            func.lpad(extract('week', StudentFiliereModel.created_at).cast(String), 2, '0')
        )
        date_format = '%Y-W%W'
    else:  # month
        # Derniers 12 mois
        start_date = datetime.now() - timedelta(days=365)
        date_part = func.concat(
            extract('year', StudentFiliereModel.created_at),
            '-',
            func.lpad(extract('month', StudentFiliereModel.created_at).cast(String), 2, '0')
        )
        date_format = '%Y-%m'
    
    # Requête pour obtenir les inscriptions par période
    result = db.query(
        date_part.label('period'),
        func.count(StudentFiliereModel.id).label('count')
    ).filter(
        StudentFiliereModel.created_at >= start_date
    ).group_by(
        date_part
    ).order_by(
        date_part
    ).all()
    
    # Formater le résultat
    trends = [{"period": str(r.period), "count": r.count} for r in result]
    
    return trends

def get_application_status_for_student(db: Session, student_id: int):
    """
    Récupère la liste des filières/écoles demandées par un étudiant avec leur statut.
    """
        
    applications = db.query(
        FiliereModel.name.label('program_name'),
        SchoolSiteModel.name.label('school_name'),
        StudentFiliereModel.status.label('status'),
        StudentFiliereModel.created_at.label('application_date')
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        FiliereModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        StudentFiliereModel.student_id == student_id
    ).order_by(
        StudentFiliereModel.created_at.desc()
    ).all()
    
    # Formater le résultat
    applications_list = [
        {
            "program": app.program_name,
            "school": app.school_name,
            "status": app.status.value,
            "date": app.application_date.strftime("%d/%m/%Y")
        }
        for app in applications
    ]
    
    return applications_list

def get_dashboard_statistics(db: Session, school_id: Optional[int] = None, student_id: Optional[int] = None, session_id: Optional[int] = None):
    """
    Fonction combinée pour obtenir toutes les statistiques nécessaires au tableau de bord.
    """
    stats = {
        "registration_summary": get_registration_statistics(db),
        "registrations_by_status": get_registrations_by_status(db, session_id),
        "enrolled_students": get_enrolled_students_count(db, session_id),
        "total_registrations": get_total_registrations(db, session_id),
        "program_distribution": get_distribution_by_program(db, session_id),
        "country_distribution_overall": get_student_distribution_by_country_overall(db)
    }
    
    # Statistiques spécifiques à l'établissement
    if school_id:
        stats["country_distribution_school"] = get_student_distribution_by_country_for_school(db, school_id)
    
    # Statistiques spécifiques à l'étudiant
    if student_id:
        stats["student_applications"] = get_application_status_for_student(db, student_id)
    
    # Tendances temporelles
    stats["registration_trends"] = {
        "daily": get_registration_trends(db, 'day'),
        "weekly": get_registration_trends(db, 'week'),
        "monthly": get_registration_trends(db, 'month')
    }
    
    return stats

def get_application_conversion_rates(db: Session, session_id: Optional[int] = None, current_user:Optional[user_schemas.User]=None):
    """
    Calcule les taux de conversion entre les différentes étapes du processus d'inscription.
    """   
    # Filtrer par session si spécifié
    query_filter = {}
    if session_id:
        query_filter = {
            "join": (FiliereSchoolSiteSessionModel, FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id),
            "filter": (FiliereSchoolSiteSessionModel.session_id == session_id)
        }
        
    HeightRoleType = None
    hierarchy_level = 100
    for role in current_user.roles:
        if hierarchy_level > role.category_permission.hierarchy_level:
            HeightRoleType = role.category_permission_id          
   
    
    # Compter les applications à chaque étape
    base_query = db.query(StudentFiliereModel)
    if (
        HeightRoleType in {
            PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            PermissionsCategoryEnum.EMBASSY,
        }
        or (
            HeightRoleType == PermissionsCategoryEnum.MINISTRY
            and current_user.country.country_iso != 'MA'
        )
    ):
        base_query= base_query.join(StudentModel).filter(StudentModel.country_id==current_user.country_id)
        
    if session_id:
        join_value = query_filter["join"]
        if isinstance(join_value, tuple):
            base_query = base_query.join(join_value[0], join_value[1])
        else:
            base_query = base_query.join(join_value)
        base_query = base_query.filter(query_filter["filter"])
    
    total_applications = base_query.count()
    validated_applications = base_query.filter(StudentFiliereModel.status == ApplicationStatus.validated).count()
    accepted_applications = base_query.filter(StudentFiliereModel.status == ApplicationStatus.accepted).count()
    enrolled_students = base_query.filter(StudentFiliereModel.status == ApplicationStatus.enrolled).count()
    
    # Calculer les taux de conversion et retourner chaque taux avec son total de référence
    rates = {
        "validation_rate": {
            "rate": round((validated_applications / total_applications * 100), 2) if total_applications > 0 else 0,
            "total": total_applications
        },
        "acceptance_rate": {
            "rate": round((accepted_applications / validated_applications * 100), 2) if validated_applications > 0 else 0,
            "total": validated_applications
        },
        "enrollment_rate": {
            "rate": round((enrolled_students / accepted_applications * 100), 2) if accepted_applications > 0 else 0,
            "total": accepted_applications
        },
        "overall_conversion": {
            "rate": round((enrolled_students / total_applications * 100), 2) if total_applications > 0 else 0,
            "total": enrolled_students
        },
        "total_applications": {
            "rate": 0,
            "total": total_applications
        }
    }
    
    return rates

def get_statistics_by_education_level(db: Session, session_id: Optional[int] = None):
    """
    Récupère les statistiques des étudiants par niveau d'éducation.
    """
    
    query = db.query(
        EducationLevelModel.name.label('level_name'),
        EducationLevelModel.level.label('level_type'),
        func.count(StudentEducationLevelModel.id).label('student_count')
    ).join(
        StudentEducationLevelModel, 
        StudentEducationLevelModel.education_level_id == EducationLevelModel.id
    ).join(
        StudentModel,
        StudentEducationLevelModel.student_id == StudentModel.id
    )
    
    if session_id:
        query = query.join(
            StudentFiliereModel,
            StudentFiliereModel.student_id == StudentModel.id
        ).join(
            FiliereSchoolSiteSessionModel,
            FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
        ).filter(
            FiliereSchoolSiteSessionModel.session_id == session_id
        )
    
    result = query.group_by(
        EducationLevelModel.name, 
        EducationLevelModel.level,
        EducationLevelModel.order
    ).order_by(
        EducationLevelModel.order
    ).all()
    
    # Formater le résultat
    education_stats = [
        {
            "level_name": r.level_name,
            "level_type": r.level_type,
            "student_count": r.student_count
        } for r in result
    ]
    
    return education_stats

def get_document_submission_statistics(db: Session):
    """
    Analyse les statistiques de soumission de documents par les étudiants.
    """
    from sqlalchemy import func, case
    documents_stats = db.query(
        DocumentToProvideModel.name.label('document_name'),
        DocumentToProvideModel.is_required.label('is_required'),
        func.count(StudentDocumentProvidedModel.id).label('submitted_count'),
        func.sum(case((StudentDocumentProvidedModel.status == Status.valid, 1), else_=0)).label('validated_count'),
        func.sum(case((StudentDocumentProvidedModel.status == Status.invalid, 1), else_=0)).label('rejected_count')
    ).outerjoin(
        StudentDocumentProvidedModel,
        StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id
    ).group_by(
        DocumentToProvideModel.id,
        DocumentToProvideModel.name,
        DocumentToProvideModel.is_required
    ).all()
    
    # Formater le résultat
    document_stats = [
        {
            "document_name": doc.document_name,
            "is_required": doc.is_required,
            "submitted_count": doc.submitted_count,
            "validated_count": doc.validated_count,
            "rejected_count": doc.rejected_count,
            "pending_count": doc.submitted_count - (doc.validated_count + doc.rejected_count)
        } for doc in documents_stats
    ]
    
    return document_stats

def get_school_performance_metrics(db: Session, session_id: Optional[int] = None, current_user:Optional[user_schemas.User]=None):
    """
    Analyse la performance des écoles en termes d'inscriptions et de taux de conversion.
    """
    HeightRoleType = None
    hierarchy_level = 100
    for role in current_user.roles:
        if hierarchy_level > role.category_permission.hierarchy_level:
            HeightRoleType = role.category_permission_id    
            
    from sqlalchemy import func, case
    query = db.query(
        SchoolModel.id.label('school_id'),
        SchoolModel.name.label('school_name'),
        func.count(StudentFiliereModel.id).label('applications_count'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.accepted, 1), else_=0)).label('accepted_count'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.enrolled, 1), else_=0)).label('enrolled_count')
    ).join(
        SchoolSiteModel, 
        SchoolSiteModel.school_id == SchoolModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    )
    
    if (
        HeightRoleType in {
            PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            PermissionsCategoryEnum.EMBASSY,
        }
        or (
            HeightRoleType == PermissionsCategoryEnum.MINISTRY
            and current_user.country.country_iso != 'MA'
        )
    ):
        query= query.join(StudentModel).filter(StudentModel.country_id==current_user.country_id)
    
    if session_id:
        query = query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    result = query.group_by(
        SchoolModel.id,
        SchoolModel.name
    ).order_by(
        func.count(StudentFiliereModel.id).desc()
    ).all()
    
    # Calculer les métriques de performance
    school_metrics = []
    for school in result:
        acceptance_rate = round((school.accepted_count / school.applications_count * 100), 2) if school.applications_count > 0 else 0
        enrollment_rate = round((school.enrolled_count / school.accepted_count * 100), 2) if school.accepted_count > 0 else 0
        
        school_metrics.append({
            "school_id": school.school_id,
            "school_name": school.school_name,
            "applications_count": school.applications_count,
            "accepted_count": school.accepted_count,
            "enrolled_count": school.enrolled_count,
            "acceptance_rate": acceptance_rate,
            "enrollment_rate": enrollment_rate
        })
    
    return school_metrics

def get_interview_statistics(db: Session, session_id: Optional[int] = None):
    """
    Analyse les statistiques des entretiens avec les étudiants.
    """
    from sqlalchemy import func, case
    query = db.query(
        func.count(InterviewModel.id).label('total_interviews'),
        func.sum(case((InterviewModel.status == InterviewStatus.pending, 1), else_=0)).label('pending_interviews'),
        func.sum(case((InterviewModel.status == InterviewStatus.scheduled, 1), else_=0)).label('scheduled_interviews'),
        func.sum(case((InterviewModel.status == InterviewStatus.completed, 1), else_=0)).label('completed_interviews')
    )
    
    if session_id:
        query = query.filter(InterviewModel.session_id == session_id)
    
    result = query.first()
    
    # Calculer les taux de complétion des entretiens
    completion_rate = round((result.completed_interviews / result.total_interviews * 100), 2) if result.total_interviews > 0 else 0
    
    interview_stats = {
        "total_interviews": result.total_interviews,
        "pending_interviews": result.pending_interviews,
        "scheduled_interviews": result.scheduled_interviews,
        "completed_interviews": result.completed_interviews,
        "completion_rate": completion_rate
    }
    
    return interview_stats

def get_payment_analytics(db: Session, session_id: Optional[int] = None):
    """
    Analyse les statistiques de paiement.
    """
    from sqlalchemy import func, case
    # Base de la requête
    base_query = db.query(FeeModel.id)
    
    if session_id:
        base_query = base_query.filter(FeeModel.session_id == session_id)
    
    fee_ids = [fee_id for (fee_id,) in base_query.all()]
    
    # Statistiques de paiement globales
    payment_summary = db.query(
        func.sum(PaymentModel.amount).label('total_amount'),
        func.count(PaymentModel.id).label('total_payments'),
        func.sum(case((PaymentModel.status == PaymentStatus.succeeded, PaymentModel.amount), else_=0)).label('successful_amount'),
        func.sum(case((PaymentModel.status == PaymentStatus.pending, PaymentModel.amount), else_=0)).label('pending_amount'),
        func.sum(case((PaymentModel.status == PaymentStatus.failed, PaymentModel.amount), else_=0)).label('failed_amount')
    ).filter(PaymentModel.fee_id.in_(fee_ids)).first()
    
    # Répartition par méthode de paiement
    payment_methods = db.query(
        PaymentModel.payment_method,
        func.count(PaymentModel.id).label('count'),
        func.sum(PaymentModel.amount).label('total_amount')
    ).filter(
        PaymentModel.fee_id.in_(fee_ids),
        PaymentModel.status == PaymentStatus.succeeded
    ).group_by(
        PaymentModel.payment_method
    ).all()
    
    # Formater les statistiques de méthodes de paiement
    method_stats = [
        {
            "method": method.payment_method.value,
            "count": method.count,
            "amount": float(method.total_amount)
        } for method in payment_methods
    ]
    
    # Résultat combiné
    payment_analytics = {
        "total_amount": float(payment_summary.total_amount) if payment_summary.total_amount else 0,
        "total_payments": payment_summary.total_payments,
        "successful_amount": float(payment_summary.successful_amount) if payment_summary.successful_amount else 0,
        "pending_amount": float(payment_summary.pending_amount) if payment_summary.pending_amount else 0,
        "failed_amount": float(payment_summary.failed_amount) if payment_summary.failed_amount else 0,
        "success_rate": round((payment_summary.successful_amount / payment_summary.total_amount * 100), 2) if payment_summary.total_amount and payment_summary.total_amount > 0 else 0,
        "payment_methods": method_stats
    }
    
    return payment_analytics

def get_information_request_statistics(db: Session):
    """
    Analyse les statistiques des demandes d'information.
    """
    from sqlalchemy import func, case
    # Comptage par type et statut
    type_status_counts = db.query(
        InformationRequestModel.type,
        InformationRequestModel.status,
        func.count(InformationRequestModel.id).label('count')
    ).group_by(
        InformationRequestModel.type,
        InformationRequestModel.status
    ).all()
    
    # Temps moyen de résolution
    avg_resolution_time = db.query(
        func.avg(
            func.extract('epoch', InformationRequestModel.updated_at - InformationRequestModel.created_at) / 3600
        ).label('avg_hours')
    ).filter(
        InformationRequestModel.status.in_([
            InformationRequestStatus.RESPONDED,
            InformationRequestStatus.CLOSED
        ])
    ).scalar()
    
    # Organiser par type
    info_types = {}
    for req_type in InformationRequestType:
        info_types[req_type.value] = {status.value: 0 for status in InformationRequestStatus}
    
    for result in type_status_counts:
        info_types[result.type.value][result.status.value] = result.count
    
    # Résultat final
    request_stats = {
        "by_type": info_types,
        "avg_resolution_hours": round(avg_resolution_time, 2) if avg_resolution_time else 0,
        "total_requests": db.query(InformationRequestModel).count(),
        "unresolved_requests": db.query(InformationRequestModel).filter(
            InformationRequestModel.status.in_([
                InformationRequestStatus.PENDING,
                InformationRequestStatus.NEEDS_MORE_INFO
            ])
        ).count()
    }
    
    return request_stats

def get_rating_statistics(db: Session):
    """
    Analyse les statistiques des évaluations données aux écoles.
    
    Cette fonction collecte et analyse les données d'évaluation pour fournir:
    - La note moyenne globale
    - Les 5 meilleurs établissements selon les évaluations
    - La distribution des notes
    - L'évolution des évaluations au fil du temps
    - Les commentaires récents les plus pertinents
    
    Returns:
        dict: Statistiques détaillées sur les évaluations
    """
    from sqlalchemy import func, desc, extract, case
    from datetime import datetime, timedelta
    
    # Filtre commun pour les évaluations actives
    active_ratings = RatingModel.is_active == True
    
    # 1. Note moyenne globale avec count total des évaluations
    avg_rating_query = db.query(
        func.avg(RatingModel.rating).label('avg_rating'),
        func.count(RatingModel.id).label('total_ratings')
    ).filter(active_ratings)
    
    avg_rating_result = avg_rating_query.first()
    avg_rating = round(avg_rating_result.avg_rating or 0, 2)
    total_ratings = avg_rating_result.total_ratings
    
    # 2. Meilleurs établissements par note avec plus de détails
    top_schools = db.query(
        SchoolModel.id.label('school_id'),
        SchoolModel.name.label('school_name'),
        SchoolSiteModel.id.label('site_id'),
        SchoolSiteModel.name.label('site_name'),
        func.avg(RatingModel.rating).label('avg_rating'),
        func.count(RatingModel.id).label('ratings_count'),
        # Ajouter distribution par étoile pour chaque école
        func.sum(case((RatingModel.rating == 5, 1), else_=0)).label('five_stars'),
        func.sum(case((RatingModel.rating == 4, 1), else_=0)).label('four_stars'),
        func.sum(case((RatingModel.rating == 3, 1), else_=0)).label('three_stars'),
        func.sum(case((RatingModel.rating == 2, 1), else_=0)).label('two_stars'),
        func.sum(case((RatingModel.rating == 1, 1), else_=0)).label('one_star')
    ).join(
        SchoolSiteModel,
        SchoolSiteModel.school_id == SchoolModel.id
    ).join(
        RatingModel,
        RatingModel.school_site_id == SchoolSiteModel.id
    ).filter(
        active_ratings
    ).group_by(
        SchoolModel.id,
        SchoolModel.name,
        SchoolSiteModel.id,
        SchoolSiteModel.name
    ).having(
        func.count(RatingModel.id) >= 5  # Au moins 5 évaluations
    ).order_by(
        desc(func.avg(RatingModel.rating)),
        desc(func.count(RatingModel.id))  # En cas d'égalité, prioriser ceux avec plus d'avis
    ).limit(5).all()
    
    # 3. Distribution des notes (améliorée pour assurer toutes les valeurs de 1 à 5)
    rating_distribution = {}
    for i in range(1, 6):
        count = db.query(func.count(RatingModel.id)).filter(
            active_ratings,
            func.round(RatingModel.rating) == i
        ).scalar() or 0
        rating_distribution[str(i)] = count
    
    # 4. Évolution des évaluations au fil du temps (6 derniers mois)
    today = datetime.now()
    six_months_ago = today - timedelta(days=180)
    
    monthly_ratings = db.query(
        extract('year', RatingModel.created_at).label('year'),
        extract('month', RatingModel.created_at).label('month'),
        func.count(RatingModel.id).label('count'),
        func.avg(RatingModel.rating).label('avg_rating')
    ).filter(
        active_ratings,
        RatingModel.created_at >= six_months_ago
    ).group_by(
        extract('year', RatingModel.created_at),
        extract('month', RatingModel.created_at)
    ).order_by(
        extract('year', RatingModel.created_at),
        extract('month', RatingModel.created_at)
    ).all()
    
    # Dictionnaire des noms de mois en français
    month_names = {
        1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
        5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 
        9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
    }
    
    trend_data = []
    for item in monthly_ratings:
        month_name = f"{month_names[int(item.month)]} {int(item.year)}"
        trend_data.append({
            "month": month_name,
            "count": item.count,
            "avg_rating": round(item.avg_rating, 2)
        })
    
    # 5. Commentaires récents les plus pertinents (avec au moins 3 étoiles)
    recent_comments = db.query(
        RatingModel.id,
        RatingModel.rating,
        RatingModel.comment,
        RatingModel.created_at,
        StudentModel.first_name,
        StudentModel.last_name,
        SchoolSiteModel.name.label('school_site_name')
    ).join(
        StudentModel,
        StudentModel.id == RatingModel.student_id
    ).join(
        SchoolSiteModel,
        SchoolSiteModel.id == RatingModel.school_site_id
    ).filter(
        active_ratings,
        RatingModel.comment.isnot(None),
        RatingModel.comment != '',
        RatingModel.rating >= 3
    ).order_by(
        desc(RatingModel.created_at)
    ).limit(5).all()
    
    # Formater les résultats
    top_school_list = [
        {
            "school_id": school.school_id,
            "school_name": school.school_name,
            "site_id": school.site_id,
            "site_name": school.site_name,
            "avg_rating": round(school.avg_rating, 2),
            "ratings_count": school.ratings_count,
            "rating_distribution": {
                "5": school.five_stars,
                "4": school.four_stars,
                "3": school.three_stars,
                "2": school.two_stars,
                "1": school.one_star
            }
        } for school in top_schools
    ]
    
    comments_list = [
        {
            "id": comment.id,
            "rating": comment.rating,
            "comment": comment.comment,
            "student_name": f"{comment.first_name} {comment.last_name[0]}.",  # Anonymisation partielle
            "school_site": comment.school_site_name,
            "date": comment.created_at.strftime("%d/%m/%Y")
        } for comment in recent_comments
    ]
    
    rating_stats = {
        "avg_rating": avg_rating,
        "total_ratings": total_ratings,
        "top_schools": top_school_list,
        "distribution": rating_distribution,
        "trend": trend_data,
        "recent_comments": comments_list
    }
    
    return rating_stats

def get_geographic_application_statistics(db: Session, session_id: Optional[int] = None):
    """
    Analyse géographique des candidatures par région/pays/ville.
    """
    from sqlalchemy import func
    # Base de la requête
    base_query = db.query(
        CountryModel.id.label('country_id'),
        CountryModel.name.label('country_name'),
        CityModel.id.label('city_id'),
        CityModel.name.label('city_name'),
        func.count(StudentFiliereModel.id).label('applications_count')
    ).join(
        StudentModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        CountryModel,
        CountryModel.id == StudentModel.country_id
    ).join(
        CityModel,
        CityModel.id == StudentModel.city_id
    )
    
    if session_id:
        base_query = base_query.join(
            FiliereSchoolSiteSessionModel,
            FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
        ).filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    results = base_query.group_by(
        CountryModel.id,
        CountryModel.name,
        CityModel.id,
        CityModel.name
    ).order_by(
        func.count(StudentFiliereModel.id).desc()
    ).all()
    
    # Organiser les données par pays et par ville
    geo_data = {}
    for result in results:
        if result.country_id not in geo_data:
            geo_data[result.country_id] = {
                "country_name": result.country_name,
                "total_applications": 0,
                "cities": {}
            }
        
        geo_data[result.country_id]["total_applications"] += result.applications_count
        geo_data[result.country_id]["cities"][result.city_id] = {
            "city_name": result.city_name,
            "applications_count": result.applications_count
        }
    
    # Transformer en liste pour le retour
    geographic_stats = [
        {
            "country_id": country_id,
            "country_name": country_data["country_name"],
            "total_applications": country_data["total_applications"],
            "cities": [
                {
                    "city_id": city_id,
                    "city_name": city_data["city_name"],
                    "applications_count": city_data["applications_count"]
                } for city_id, city_data in country_data["cities"].items()
            ]
        } for country_id, country_data in geo_data.items()
    ]
    
    return geographic_stats

def get_domain_statistics(db: Session, session_id: Optional[int] = None):
    """
    Analyse les statistiques des domaines d'étude.
    """
    from sqlalchemy import func
    # Popularité des domaines (nombre de candidatures)
    domain_popularity = db.query(
        DomainModel.id.label('domain_id'),
        DomainModel.name.label('domain_name'),
        func.count(StudentFiliereModel.id).label('applications_count')
    ).join(
        FiliereModel,
        FiliereModel.domain_id == DomainModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    )
    
    if session_id:
        domain_popularity = domain_popularity.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    domain_popularity = domain_popularity.group_by(
        DomainModel.id,
        DomainModel.name
    ).order_by(
        func.count(StudentFiliereModel.id).desc()
    ).all()
    
    # Origine des étudiants par domaine (background académique)
    student_backgrounds = db.query(
        DomainModel.id.label('current_domain_id'),
        DomainModel.name.label('current_domain_name'),
        StudentEducationLevelModel.domain_id.label('previous_domain_id'),
        func.count(StudentEducationLevelModel.id).label('student_count')
    ).join(
        FiliereModel,
        FiliereModel.domain_id == DomainModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        StudentEducationLevelModel,
        StudentEducationLevelModel.student_id == StudentFiliereModel.student_id
    ).filter(
        StudentEducationLevelModel.is_current == True
    )
    
    if session_id:
        student_backgrounds = student_backgrounds.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    student_backgrounds = student_backgrounds.group_by(
        DomainModel.id,
        DomainModel.name,
        StudentEducationLevelModel.domain_id
    ).order_by(
        DomainModel.id,
        func.count(StudentEducationLevelModel.id).desc()
    ).all()
    
    # Traitement des données pour le background des étudiants
    background_data = {}
    for result in student_backgrounds:
        if result.current_domain_id not in background_data:
            background_data[result.current_domain_id] = {
                "domain_name": result.current_domain_name,
                "backgrounds": {}
            }
        
        # Si le domaine précédent est NULL, on le considère comme "Autre"
        previous_domain_id = result.previous_domain_id or "other"
        background_data[result.current_domain_id]["backgrounds"][previous_domain_id] = result.student_count
    
    # Résultat final
    domain_stats = {
        "popularity": [
            {
                "domain_id": domain.domain_id,
                "domain_name": domain.domain_name,
                "applications_count": domain.applications_count
            } for domain in domain_popularity
        ],
        "background_transitions": [
            {
                "domain_id": domain_id,
                "domain_name": data["domain_name"],
                "backgrounds": data["backgrounds"]
            } for domain_id, data in background_data.items()
        ]
    }
    
    return domain_stats

def get_comprehensive_dashboard_statistics(db: Session, school_id: Optional[int] = None, student_id: Optional[int] = None, session_id: Optional[int] = None):
    """
    Fonction combinée pour obtenir toutes les statistiques nécessaires au tableau de bord enrichi.
    """
    stats = {
        # Statistiques de base
        "registration_summary": get_registration_statistics(db),
        "registrations_by_status": get_registrations_by_status(db, session_id),
        "enrolled_students": get_enrolled_students_count(db, session_id),
        "total_registrations": get_total_registrations(db, session_id),
        
        # Analyses de performance
        "conversion_rates": get_application_conversion_rates(db, session_id),
        "interview_stats": get_interview_statistics(db, session_id),
        "payment_analytics": get_payment_analytics(db, session_id),
        
        # Distributions
        "program_distribution": get_distribution_by_program(db, session_id),
        "country_distribution_overall": get_student_distribution_by_country_overall(db),
        "education_level_stats": get_statistics_by_education_level(db, session_id),
        "domain_statistics": get_domain_statistics(db, session_id),
        
        # Analyses de qualité
        "document_submission_stats": get_document_submission_statistics(db),
        "information_request_stats": get_information_request_statistics(db),
        "rating_statistics": get_rating_statistics(db),
        
        # Analyses géographiques
        "geographic_analysis": get_geographic_application_statistics(db, session_id),
        
        # Performance des écoles
        "school_performance": get_school_performance_metrics(db, session_id)
    }
    
    # Statistiques spécifiques à l'établissement
    if school_id:
        stats["country_distribution_school"] = get_student_distribution_by_country_for_school(db, school_id)
    
    # Statistiques spécifiques à l'étudiant
    if student_id:
        stats["student_applications"] = get_application_status_for_student(db, student_id)
    
    # Tendances temporelles
    stats["registration_trends"] = {
        "daily": get_registration_trends(db, 'day'),
        "weekly": get_registration_trends(db, 'week'),
        "monthly": get_registration_trends(db, 'month')
    }
    
    return stats

#################################################
################### Statistics ##################
################## school admin #################
#################################################

def get_school_administrator_dashboard(db: Session, admin_id: int, session_id: Optional[int] = None):
    """
    Fournit un ensemble complet de statistiques pour l'administrateur d'une école.
    
    Args:
        db (Session): Session de base de données
        admin_id (int): ID de l'administrateur de l'école
        session_id (Optional[int]): ID de la session (si filtrage par session)
    
    Returns:
        dict: Statistiques complètes pour le tableau de bord administrateur
    """
    # Récupérer l'école associée à l'administrateur
    
    admin = db.query(UserModel).filter(UserModel.id == admin_id).first()
    if not admin or not admin.school_id:
        raise HTTPException(status_code=404, detail="Administrateur d'école non trouvé ou non associé à une école")
    
    school_id = admin.school_id
    
    # Récupérer toutes les statistiques pertinentes
    stats = {
        "school_overview": get_school_overview(db, school_id, session_id),
        "school_sites": get_school_sites_statistics(db, school_id, session_id),
        "registration_stats": get_school_registration_statistics(db, school_id, session_id),
        "financial_stats": get_school_financial_statistics(db, school_id, session_id),
        "student_demographics": get_school_student_demographics(db, school_id, session_id),
        "program_performance": get_school_program_performance(db, school_id, session_id),
        "conversion_funnel": get_school_conversion_funnel(db, school_id, session_id),
        "document_validation": get_school_document_validation_stats(db, school_id, session_id)
    }
    
    return stats

def get_school_overview(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit une vue d'ensemble de l'école et ses statistiques clés.
    """
    
    # Récupérer les informations de base de l'école
    school = db.query(SchoolModel).filter(SchoolModel.id == school_id).first()
    
    # Compter les sites de l'école
    school_sites_count = db.query(SchoolSiteModel).filter(SchoolSiteModel.school_id == school_id, SchoolSiteModel.is_active == True).count()
    
    # Base query pour filtrer par session si nécessaire
    base_query = db.query(StudentFiliereModel).join(
        FiliereSchoolSiteSessionModel, 
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        base_query = base_query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    # Compter les candidatures par statut
    status_counts = db.query(
        StudentFiliereModel.status,
        func.count(StudentFiliereModel.id).label('count')
    ).join(
        FiliereSchoolSiteSessionModel, 
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        status_counts = status_counts.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    status_counts = status_counts.group_by(StudentFiliereModel.status).all()
    
    # Formater les résultats du statut
    status_data = {status.value: 0 for status in ApplicationStatus}
    for status, count in status_counts:
        status_data[status.value] = count
    
    # Calculer les totaux
    total_applications = sum(status_data.values())
    completed_applications = status_data.get(ApplicationStatus.enrolled.value, 0)
    completion_rate = round((completed_applications / total_applications * 100), 2) if total_applications > 0 else 0
    
    # Retourner le résumé de l'école
    return {
        "school_name": school.name if school else None,
        "school_type": school.type.value if school and school.type else None,
        "year_founded": school.year_founded if school else None,
        "school_sites_count": school_sites_count,
        "total_applications": total_applications,
        "applications_by_status": status_data,
        "completed_applications": completed_applications,
        "completion_rate": completion_rate
    }

def get_school_sites_statistics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques détaillées pour chaque site d'école.
    """

    
    # Récupérer tous les sites de l'école
    school_sites = db.query(SchoolSiteModel).filter(SchoolSiteModel.school_id == school_id, SchoolSiteModel.is_active == True).all()
    
    sites_stats = []
    for site in school_sites:
        # Base query pour les candidatures de ce site
        site_applications = db.query(StudentFiliereModel).join(
            FiliereSchoolSiteSessionModel, 
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).filter(
            FiliereSchoolSiteSessionModel.school_site_id == site.id
        )
        
        if session_id:
            site_applications = site_applications.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        # Compter les candidatures par statut pour ce site
        status_counts = db.query(
            StudentFiliereModel.status,
            func.count(StudentFiliereModel.id).label('count')
        ).join(
            FiliereSchoolSiteSessionModel, 
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).filter(
            FiliereSchoolSiteSessionModel.school_site_id == site.id
        )
        
        if session_id:
            status_counts = status_counts.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        status_counts = status_counts.group_by(StudentFiliereModel.status).all()
        
        # Formater les résultats du statut
        status_data = {status.value: 0 for status in ApplicationStatus}
        for status, count in status_counts:
            status_data[status.value] = count
        
        # Calculer les totaux pour ce site
        total_site_applications = sum(status_data.values())
        completed_site_applications = status_data.get(ApplicationStatus.enrolled.value, 0)
        site_completion_rate = round((completed_site_applications / total_site_applications * 100), 2) if total_site_applications > 0 else 0
        
        # Statistiques financières pour ce site
        financial_stats = db.query(
            func.sum(PaymentModel.amount).label('total_amount'),
            func.count(PaymentModel.id).label('total_payments'),
            func.sum(case((PaymentModel.status == PaymentStatus.succeeded, PaymentModel.amount), else_=0)).label('successful_amount')
        ).join(
            StudentFiliereModel,
            PaymentModel.student_id == StudentFiliereModel.student_id
        ).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).filter(
            FiliereSchoolSiteSessionModel.school_site_id == site.id
        )
        
        if session_id:
            financial_stats = financial_stats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        financial_stats = financial_stats.first()
        
        # Disponibilité des places
        available_seats = db.query(
            func.sum(FiliereSchoolSiteSessionModel.available_seats).label('total_seats')
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            SchoolSiteModel.school_id == school_id,
            FiliereSchoolSiteSessionModel.filiere_id == site.id
        )
        
        if session_id:
            available_seats = available_seats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        available_seats = available_seats.scalar() or 0
        
        # Calculer le taux d'occupation
        occupation_rate = round((completed_site_applications / available_seats * 100), 2) if available_seats > 0 else 0
        
        # Ajouter les statistiques de ce site
        sites_stats.append({
            "site_id": site.id,
            "site_name": site.name,
            "address": site.address,
            "city": site.city.name if site.city else None,
            "country": site.country.name if site.country else None,
            "total_applications": total_site_applications,
            "applications_by_status": status_data,
            "completed_applications": completed_site_applications,
            "completion_rate": site_completion_rate,
            "financial_summary": {
                "total_amount": float(financial_stats.total_amount) if financial_stats.total_amount else 0,
                "total_payments": financial_stats.total_payments,
                "successful_amount": float(financial_stats.successful_amount) if financial_stats.successful_amount else 0,
                "payment_rate": round((financial_stats.successful_amount / financial_stats.total_amount * 100), 2) if financial_stats.total_amount and financial_stats.total_amount > 0 else 0,
                "average_payment": float(financial_stats.successful_amount / completed_site_applications) if financial_stats.successful_amount and completed_site_applications > 0 else 0
            },
            "rating": float(site.average_rating) if hasattr(site, 'average_rating') else 0
        })
    
    return sites_stats


def get_school_registration_statistics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques détaillées sur les inscriptions pour l'école.
    """
    
    # Base query
    base_query = db.query(StudentFiliereModel).join(
        FiliereSchoolSiteSessionModel, 
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        base_query = base_query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    # Total des inscriptions
    total_registrations = base_query.count()
    
    # Inscriptions par statut
    status_counts = db.query(
        StudentFiliereModel.status,
        func.count(StudentFiliereModel.id).label('count')
    ).join(
        FiliereSchoolSiteSessionModel, 
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        status_counts = status_counts.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    status_counts = status_counts.group_by(StudentFiliereModel.status).all()
    
    # Formater les résultats du statut
    status_data = {status.value: 0 for status in ApplicationStatus}
    for status, count in status_counts:
        status_data[status.value] = count
    
    # Calcul des taux de conversion
    valid_applications = status_data.get(ApplicationStatus.validated.value, 0)
    accepted_applications = status_data.get(ApplicationStatus.accepted.value, 0)
    enrolled_students = status_data.get(ApplicationStatus.enrolled.value, 0)
    
    validation_rate = round((valid_applications / total_registrations * 100), 2) if total_registrations > 0 else 0
    acceptance_rate = round((accepted_applications / valid_applications * 100), 2) if valid_applications > 0 else 0
    enrollment_rate = round((enrolled_students / accepted_applications * 100), 2) if accepted_applications > 0 else 0
    overall_conversion = round((enrolled_students / total_registrations * 100), 2) if total_registrations > 0 else 0
    
    # Top 5 des filières par nombre d'inscriptions
    top_programs = db.query(
        FiliereModel.id.label('filiere_id'),
        FiliereModel.name.label('filiere_name'),
        func.count(StudentFiliereModel.id).label('applications_count')
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        top_programs = top_programs.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    top_programs = top_programs.group_by(
        FiliereModel.id,
        FiliereModel.name
    ).order_by(
        desc(func.count(StudentFiliereModel.id))
    ).limit(5).all()
    
    # Tendance des inscriptions sur les 6 derniers mois
    now = datetime.now()
    six_months_ago = now - timedelta(days=180)
    
    monthly_trend = db.query(
        func.date_trunc('month', StudentFiliereModel.created_at).label('month'),
        func.count(StudentFiliereModel.id).label('count')
    ).join(
        FiliereSchoolSiteSessionModel, 
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.created_at >= six_months_ago
    )
    
    if session_id:
        monthly_trend = monthly_trend.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    monthly_trend = monthly_trend.group_by(
        func.date_trunc('month', StudentFiliereModel.created_at)
    ).order_by(
        func.date_trunc('month', StudentFiliereModel.created_at)
    ).all()
    
    # Dictionnaire des noms de mois en français
    month_names = {
        1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
        5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 
        9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
    }
    
    # Retourner les statistiques complètes
    return {
        "total_registrations": total_registrations,
        "registrations_by_status": status_data,
        "conversion_rates": {
            "validation_rate": {
                "rate": validation_rate,
                "total": total_registrations
            },
            "acceptance_rate": {
                "rate": acceptance_rate,
                "total": valid_applications
            },
            "enrollment_rate": {
                "rate": enrollment_rate,
                "total": accepted_applications
            },
            "overall_conversion": {
                "rate": overall_conversion,
                "total": total_registrations
            }
        },
        "top_programs": [
            {
                "program_id": program.filiere_id,
                "program_name": program.filiere_name,
                "applications_count": program.applications_count
            } for program in top_programs
        ],
        "monthly_trend": [
            {
                "month": f"{month_names[month.month.month]} {month.month.year}",
                "count": month.count
            } for month in monthly_trend
        ]
    }
    
def get_school_financial_statistics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques financières détaillées pour une école donnée (et optionnellement une session).
    """

    base_filters = [
        SchoolSiteModel.school_id == school_id
    ]

    if session_id:
        base_filters.append(FiliereSchoolSiteSessionModel.session_id == session_id)

    # Résumé global des paiements
    payment_summary = db.query(
        func.sum(PaymentModel.amount).label('total_amount'),
        func.count(PaymentModel.id).label('total_payments'),
        func.sum(case((PaymentModel.status == PaymentStatus.succeeded, PaymentModel.amount), else_=0)).label('successful_amount'),
        func.sum(case((PaymentModel.status == PaymentStatus.pending, PaymentModel.amount), else_=0)).label('pending_amount'),
        func.sum(case((PaymentModel.status == PaymentStatus.failed, PaymentModel.amount), else_=0)).label('failed_amount')
    ).join(StudentFiliereModel, PaymentModel.student_id == StudentFiliereModel.student_id
    ).join(FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(SchoolSiteModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(*base_filters).first()

    # Paiements par méthode
    payment_methods = db.query(
        PaymentModel.payment_method,
        func.count(PaymentModel.id).label('count'),
        func.sum(PaymentModel.amount).label('total_amount')
    ).join(StudentFiliereModel, PaymentModel.student_id == StudentFiliereModel.student_id
    ).join(FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(SchoolSiteModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        *base_filters,
        PaymentModel.status == PaymentStatus.succeeded
    ).group_by(PaymentModel.payment_method).all()

    # Tendance mensuelle
    monthly_revenue = db.query(
        func.date_trunc('month', PaymentModel.date).label('month'),
        func.sum(PaymentModel.amount).label('amount')
    ).join(StudentFiliereModel, PaymentModel.student_id == StudentFiliereModel.student_id
    ).join(FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(SchoolSiteModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        *base_filters,
        PaymentModel.status == PaymentStatus.succeeded
    ).group_by(
        func.date_trunc('month', PaymentModel.date)
    ).order_by(
        func.date_trunc('month', PaymentModel.date)
    ).all()

    # Revenus par catégorie de frais
    revenue_by_category = db.query(
        FeeModel.category,
        func.sum(PaymentModel.amount).label('amount')
    ).join(PaymentModel, PaymentModel.fee_id == FeeModel.id
    ).join(StudentFiliereModel, PaymentModel.student_id == StudentFiliereModel.student_id
    ).join(FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(SchoolSiteModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        *base_filters,
        PaymentModel.status == PaymentStatus.succeeded
    ).group_by(FeeModel.category).all()

    return {
        "summary": {
            "total_amount": float(payment_summary.total_amount or 0),
            "total_payments": payment_summary.total_payments or 0,
            "successful_amount": float(payment_summary.successful_amount or 0),
            "pending_amount": float(payment_summary.pending_amount or 0),
            "failed_amount": float(payment_summary.failed_amount or 0),
            "success_rate": round(
                (payment_summary.successful_amount or 0) / payment_summary.total_amount * 100, 2
            ) if payment_summary.total_amount else 0
        },
        "payment_methods": [
            {
                "method": m.payment_method.value,
                "count": m.count,
                "amount": float(m.total_amount or 0)
            } for m in payment_methods
        ],
        "monthly_revenue": [
            {
                "month": m.month.strftime("%Y-%m"),
                "amount": float(m.amount or 0)
            } for m in monthly_revenue
        ],
        "revenue_by_category": [
            {
                "category": c.category.value,
                "amount": float(c.amount or 0)
            } for c in revenue_by_category
        ]
    }

def get_school_student_demographics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques démographiques complètes sur les étudiants inscrits à une école spécifique.
    
    Cette fonction analyse:
    - La répartition par genre
    - La répartition par pays d'origine
    - La répartition par niveau d'éducation déjà obtenu par les étudiants (leur niveau actuel)
    - La répartition par âge
    - La répartition par domaine d'études disponible dans l'école
    
    Args:
        db (Session): Session de base de données
        school_id (int): Identifiant de l'école à analyser
        session_id (Optional[int]): Identifiant de la session académique (optionnel)
        
    Returns:
        dict: Statistiques démographiques détaillées des étudiants inscrits
    """
    from sqlalchemy import func, distinct, cast, Integer
    from datetime import date
    
    # Requête de base pour les étudiants inscrits à cette école
    base_query = db.query(StudentModel).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    # Filtrer par session si spécifiée
    if session_id:
        base_query = base_query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    # 1. Nombre total d'étudiants inscrits
    total_students = base_query.count()

    # 2. Distribution par genre
    gender_distribution = db.query(
        StudentModel.gender,
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        gender_distribution = gender_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    gender_distribution = gender_distribution.group_by(StudentModel.gender).all()

    # 3. Distribution par pays d'origine
    country_distribution = db.query(
        CountryModel.id.label('country_id'),
        CountryModel.name.label('country_name'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        StudentModel,
        StudentModel.country_id == CountryModel.id
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        country_distribution = country_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    country_distribution = country_distribution.group_by(
        CountryModel.id,
        CountryModel.name
    ).order_by(func.count(distinct(StudentModel.id)).desc()).all()

    # 4. Distribution par niveau d'éducation le plus élevé obtenu par les étudiants
    # D'abord, obtenir la liste de tous les étudiants inscrits
    enrolled_students = db.query(
        StudentModel.id.label('student_id')
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        enrolled_students = enrolled_students.filter(
            FiliereSchoolSiteSessionModel.session_id == session_id
        )

    enrolled_students = enrolled_students.subquery()

    # Trouver le niveau d'éducation le plus élevé pour chaque étudiant inscrit
    highest_edu_levels = db.query(
        StudentEducationLevelModel.student_id,
        func.max(EducationLevelModel.order).label('max_order')
    ).join(
        EducationLevelModel,
        StudentEducationLevelModel.education_level_id == EducationLevelModel.id
    ).filter(
        StudentEducationLevelModel.student_id.in_(
            select(enrolled_students.c.student_id)
        )
    ).group_by(
        StudentEducationLevelModel.student_id
    ).subquery()

    # Obtenir la distribution des niveaux d'éducation
    education_distribution = db.query(
        EducationLevelModel.id.label('level_id'),
        EducationLevelModel.name.label('level_name'),
        EducationLevelModel.level.label('level_type'),
        func.count(distinct(StudentEducationLevelModel.student_id)).label('count')
    ).join(
        StudentEducationLevelModel,
        (StudentEducationLevelModel.education_level_id == EducationLevelModel.id)
    ).join(
        highest_edu_levels,
        (StudentEducationLevelModel.student_id == highest_edu_levels.c.student_id) & 
        (EducationLevelModel.order == highest_edu_levels.c.max_order)
    ).filter(
        StudentEducationLevelModel.student_id.in_(
            select(enrolled_students.c.student_id)
        )
    ).group_by(
        EducationLevelModel.id,
        EducationLevelModel.name,
        EducationLevelModel.level
    ).order_by(EducationLevelModel.order).all()

    # Ajouter une catégorie pour les étudiants sans niveau d'éducation enregistré
    students_with_education = db.query(
        func.count(distinct(highest_edu_levels.c.student_id))
    ).scalar()

    if students_with_education < total_students:
        education_distribution.append({
            "level_id": None,
            "level_name": "Non spécifié",
            "level_type": None,
            "count": total_students - students_with_education
        })
        
    # v2 just valid 
    # 4. Distribution par niveau d'éducation le plus élevé obtenu par les étudiants
    # Crée une CTE (Common Table Expression) pour trouver le niveau d'éducation le plus élevé de chaque étudiant
    # highest_edu_levels = db.query(
    #     StudentEducationLevelModel.student_id,
    #     func.max(EducationLevelModel.order).label('max_order')
    # ).join(
    #     EducationLevelModel,
    #     StudentEducationLevelModel.education_level_id == EducationLevelModel.id
    # ).filter(
    #     StudentEducationLevelModel.status == Status.valid  # Ne considérer que les niveaux validés
    # ).group_by(
    #     StudentEducationLevelModel.student_id
    # ).subquery()

    # education_distribution = db.query(
    #     EducationLevelModel.id.label('level_id'),
    #     EducationLevelModel.name.label('level_name'),
    #     EducationLevelModel.level.label('level_type'),
    #     func.count(distinct(StudentModel.id)).label('count')
    # ).select_from(StudentModel).join(
    #     StudentFiliereModel,
    #     StudentModel.id == StudentFiliereModel.student_id
    # ).join(
    #     FiliereSchoolSiteSessionModel,
    #     StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    # ).join(
    #     SchoolSiteModel,
    #     FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    # ).join(
    #     highest_edu_levels,
    #     StudentModel.id == highest_edu_levels.c.student_id
    # ).join(
    #     StudentEducationLevelModel,
    #     (StudentModel.id == StudentEducationLevelModel.student_id) & 
    #     (StudentEducationLevelModel.status == Status.valid)
    # ).join(
    #     EducationLevelModel,
    #     (StudentEducationLevelModel.education_level_id == EducationLevelModel.id) & 
    #     (EducationLevelModel.order == highest_edu_levels.c.max_order)
    # ).filter(
    #     SchoolSiteModel.school_id == school_id,
    #     StudentFiliereModel.status == ApplicationStatus.enrolled
    # )

    # if session_id:
    #     education_distribution = education_distribution.filter(
    #         FiliereSchoolSiteSessionModel.session_id == session_id
    #     )

    # education_distribution = education_distribution.group_by(
    #     EducationLevelModel.id,
    #     EducationLevelModel.name,
    #     EducationLevelModel.level
    # ).order_by(func.count(distinct(StudentModel.id)).desc()).all()
        
    
    # 5. Distribution par âge
    today = date.today()
    age_expression = func.extract('year', func.age(today, StudentModel.date_of_birth))

    age_distribution = db.query(
        cast(age_expression, Integer).label('age'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled,
        StudentModel.date_of_birth.isnot(None)
    )

    if session_id:
        age_distribution = age_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    age_distribution = age_distribution.group_by(age_expression).order_by(age_expression).all()

    # 6. Distribution par domaine d'études disponible dans l'école
    # Cette requête montre la répartition des étudiants dans les différents domaines offerts par l'école
    domain_distribution = db.query(
        DomainModel.id.label('domain_id'),
        DomainModel.name.label('domain_name'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        FiliereModel,
        FiliereModel.domain_id == DomainModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        StudentModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        domain_distribution = domain_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    domain_distribution = domain_distribution.group_by(
        DomainModel.id,
        DomainModel.name
    ).order_by(func.count(distinct(StudentModel.id)).desc()).all()

    # 7. Distribution par filière choisie
    current_filiere_distribution = db.query(
        FiliereModel.id.label('filiere_id'),
        FiliereModel.name.label('filiere_name'),
        FiliereModel.code.label('filiere_code'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        StudentModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        current_filiere_distribution = current_filiere_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    current_filiere_distribution = current_filiere_distribution.group_by(
        FiliereModel.id,
        FiliereModel.name,
        FiliereModel.code
    ).order_by(func.count(distinct(StudentModel.id)).desc()).all()

    # 8. Obtenir le nom de l'école et de la session pour le contexte
    school_name = db.query(SchoolModel.name).filter(SchoolModel.id == school_id).scalar() or "Inconnu"
    session_name = None
    if session_id:
        session_name = db.query(SessionModel.name).filter(SessionModel.id == session_id).scalar() or "Inconnu"

    # Mettre en forme les résultats
    return {
        "school_id": school_id,
        "school_name": school_name,
        "session_id": session_id,
        "session_name": session_name,
        "total_students": total_students,
        "gender_distribution": {gender.gender.value: gender.count for gender in gender_distribution},
        "country_distribution": [
            {"country_id": country.country_id, "country": country.country_name, "count": country.count, "percentage": round((country.count / total_students * 100), 2) if total_students > 0 else 0}
            for country in country_distribution
        ],
        "education_distribution": [
            {"level_id": level.level_id, "level": level.level_name, "type": level.level_type, "count": level.count, "percentage": round((level.count / total_students * 100), 2) if total_students > 0 else 0}
            for level in education_distribution
        ],
        "age_distribution": [
            {"age": age.age, "count": age.count, "percentage": round((age.count / total_students * 100), 2) if total_students > 0 else 0}
            for age in age_distribution
        ],
        "domain_distribution": [
            {"domain_id": domain.domain_id, "domain": domain.domain_name, "count": domain.count, "percentage": round((domain.count / total_students * 100), 2) if total_students > 0 else 0}
            for domain in domain_distribution
        ],
        "current_filiere_distribution": [
            {"filiere_id": filiere.filiere_id, "filiere": filiere.filiere_name, "code": filiere.filiere_code, "count": filiere.count, "percentage": round((filiere.count / total_students * 100), 2) if total_students > 0 else 0}
            for filiere in current_filiere_distribution
        ]
    }
    """
    Fournit des statistiques démographiques complètes sur les étudiants inscrits à une école spécifique.
    
    Cette fonction analyse:
    - La répartition par genre
    - La répartition par pays d'origine
    - La répartition par niveau d'éducation le plus élevé déjà obtenu par les étudiants
    - La répartition par âge
    - La répartition par domaine d'études disponible dans l'école
    
    Args:
        db (Session): Session de base de données
        school_id (int): Identifiant de l'école à analyser
        session_id (Optional[int]): Identifiant de la session académique (optionnel)
        
    Returns:
        dict: Statistiques démographiques détaillées des étudiants inscrits
    """
    from sqlalchemy import func, distinct, cast, Integer
    from datetime import date
    
    # Requête de base pour les étudiants inscrits à cette école
    base_query = db.query(StudentModel).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    # Filtrer par session si spécifiée
    if session_id:
        base_query = base_query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    # 1. Nombre total d'étudiants inscrits
    total_students = base_query.count()

    # 2. Distribution par genre
    gender_distribution = db.query(
        StudentModel.gender,
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        gender_distribution = gender_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    gender_distribution = gender_distribution.group_by(StudentModel.gender).all()

    # 3. Distribution par pays d'origine
    country_distribution = db.query(
        CountryModel.id.label('country_id'),
        CountryModel.name.label('country_name'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        StudentModel,
        StudentModel.country_id == CountryModel.id
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        country_distribution = country_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    country_distribution = country_distribution.group_by(
        CountryModel.id,
        CountryModel.name
    ).order_by(func.count(distinct(StudentModel.id)).desc()).all()

    # 4. Distribution par niveau d'éducation le plus élevé déjà obtenu par les étudiants
    # Approche qui priorise le diplôme marqué comme "current" s'il existe et qu'il est le plus élevé,
    # sinon prend le diplôme le plus élevé, en utilisant la syntaxe case() compatible
    
    # 1. Identifions les étudiants et leurs niveaux d'éducation
    # Déterminons quels niveaux d'éducation utiliser pour chaque étudiant avec une sous-requête
    student_edu_levels = db.query(
        StudentModel.id.label('student_id'),
        func.coalesce(
            # Si l'étudiant a un niveau "current" qui est >= à son niveau maximum, utiliser ce niveau
            func.max(
                case(
                    (StudentEducationLevelModel.is_current == True, EducationLevelModel.id),
                    else_=None
                )
            ),
            # Sinon, utiliser le niveau avec l'ordre le plus élevé
            func.max(
                case(
                    (EducationLevelModel.order == func.max(EducationLevelModel.order).over(partition_by=StudentModel.id), EducationLevelModel.id),
                    else_=None
                )
            )
        ).label('education_level_id')
    ).join(
        StudentEducationLevelModel,
        StudentModel.id == StudentEducationLevelModel.student_id
    ).join(
        EducationLevelModel,
        StudentEducationLevelModel.education_level_id == EducationLevelModel.id
    ).filter(
        StudentEducationLevelModel.status == Status.valid
    ).group_by(
        StudentModel.id
    ).subquery()

    # 2. Maintenant, utiliser cette sous-requête pour obtenir la distribution des niveaux d'éducation
    education_distribution = db.query(
        EducationLevelModel.id.label('level_id'),
        EducationLevelModel.name.label('level_name'),
        EducationLevelModel.level.label('level_type'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        student_edu_levels,
        student_edu_levels.c.education_level_id == EducationLevelModel.id
    ).join(
        StudentModel,
        StudentModel.id == student_edu_levels.c.student_id
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        education_distribution = education_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    education_distribution = education_distribution.group_by(
        EducationLevelModel.id,
        EducationLevelModel.name,
        EducationLevelModel.level
    ).order_by(func.count(distinct(StudentModel.id)).desc()).all()

    # 5. Distribution par âge
    today = date.today()
    age_expression = func.extract('year', func.age(today, StudentModel.date_of_birth))

    age_distribution = db.query(
        cast(age_expression, Integer).label('age'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled,
        StudentModel.date_of_birth.isnot(None)
    )

    if session_id:
        age_distribution = age_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    age_distribution = age_distribution.group_by(age_expression).order_by(age_expression).all()

    # 6. Distribution par domaine d'études disponible dans l'école
    # Cette requête montre la répartition des étudiants dans les différents domaines offerts par l'école
    domain_distribution = db.query(
        DomainModel.id.label('domain_id'),
        DomainModel.name.label('domain_name'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        FiliereModel,
        FiliereModel.domain_id == DomainModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        StudentModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        domain_distribution = domain_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    domain_distribution = domain_distribution.group_by(
        DomainModel.id,
        DomainModel.name
    ).order_by(func.count(distinct(StudentModel.id)).desc()).all()

    # 7. Distribution par filière choisie
    current_filiere_distribution = db.query(
        FiliereModel.id.label('filiere_id'),
        FiliereModel.name.label('filiere_name'),
        FiliereModel.code.label('filiere_code'),
        func.count(distinct(StudentModel.id)).label('count')
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        StudentModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )

    if session_id:
        current_filiere_distribution = current_filiere_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    current_filiere_distribution = current_filiere_distribution.group_by(
        FiliereModel.id,
        FiliereModel.name,
        FiliereModel.code
    ).order_by(func.count(distinct(StudentModel.id)).desc()).all()

    # 8. Obtenir le nom de l'école et de la session pour le contexte
    school_name = db.query(SchoolModel.name).filter(SchoolModel.id == school_id).scalar() or "Inconnu"
    session_name = None
    if session_id:
        session_name = db.query(SessionModel.name).filter(SessionModel.id == session_id).scalar() or "Inconnu"

    # Mettre en forme les résultats
    return {
        "school_id": school_id,
        "school_name": school_name,
        "session_id": session_id,
        "session_name": session_name,
        "total_students": total_students,
        "gender_distribution": {gender.gender.value: gender.count for gender in gender_distribution},
        "country_distribution": [
            {"country_id": country.country_id, "country": country.country_name, "count": country.count, "percentage": round((country.count / total_students * 100), 2) if total_students > 0 else 0}
            for country in country_distribution
        ],
        "education_distribution": [
            {"level_id": level.level_id, "level": level.level_name, "type": level.level_type, "count": level.count, "percentage": round((level.count / total_students * 100), 2) if total_students > 0 else 0}
            for level in education_distribution
        ],
        "age_distribution": [
            {"age": age.age, "count": age.count, "percentage": round((age.count / total_students * 100), 2) if total_students > 0 else 0}
            for age in age_distribution
        ],
        "domain_distribution": [
            {"domain_id": domain.domain_id, "domain": domain.domain_name, "count": domain.count, "percentage": round((domain.count / total_students * 100), 2) if total_students > 0 else 0}
            for domain in domain_distribution
        ],
        "current_filiere_distribution": [
            {"filiere_id": filiere.filiere_id, "filiere": filiere.filiere_name, "code": filiere.filiere_code, "count": filiere.count, "percentage": round((filiere.count / total_students * 100), 2) if total_students > 0 else 0}
            for filiere in current_filiere_distribution
        ]
    }
    
def get_school_program_performance(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques sur la performance des programmes (filières) de l'école.
    """

    # Base query pour les filières de cette école
    base_query = db.query(FiliereModel).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    ).distinct()
    
    if session_id:
        base_query = base_query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    # Obtenir toutes les filières uniques de l'école
    filieres = base_query.all()
    
    program_stats = []
    for filiere in filieres:
        # Compter les candidatures par statut pour cette filière
        status_counts = db.query(
            StudentFiliereModel.status,
            func.count(StudentFiliereModel.id).label('count')
        ).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            SchoolSiteModel.school_id == school_id,
            FiliereSchoolSiteSessionModel.filiere_id == filiere.id
        )
        
        if session_id:
            status_counts = status_counts.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        status_counts = status_counts.group_by(StudentFiliereModel.status).all()
        
        # Formater les résultats du statut
        status_data = {status.value: 0 for status in ApplicationStatus}
        for status, count in status_counts:
            status_data[status.value] = count
        
        # Calculer les totaux pour cette filière
        total_applications = sum(status_data.values())
        valid_applications = status_data.get(ApplicationStatus.validated.value, 0)
        accepted_applications = status_data.get(ApplicationStatus.accepted.value, 0)
        enrolled_students = status_data.get(ApplicationStatus.enrolled.value, 0)
        
        # Calculer les taux de conversion
        validation_rate = round((valid_applications / total_applications * 100), 2) if total_applications > 0 else 0
        acceptance_rate = round((accepted_applications / valid_applications * 100), 2) if valid_applications > 0 else 0
        enrollment_rate = round((enrolled_students / accepted_applications * 100), 2) if accepted_applications > 0 else 0
        overall_conversion = round((enrolled_students / total_applications * 100), 2) if total_applications > 0 else 0
        
        # Statistiques financières pour cette filière
        financial_stats = db.query(
            func.sum(PaymentModel.amount).label('total_amount'),
            func.count(PaymentModel.id).label('total_payments'),
            func.sum(case((PaymentModel.status == PaymentStatus.succeeded, PaymentModel.amount), else_=0)).label('successful_amount')
        ).join(
            StudentFiliereModel,
            PaymentModel.student_id == StudentFiliereModel.student_id
        ).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            SchoolSiteModel.school_id == school_id,
            FiliereSchoolSiteSessionModel.filiere_id == filiere.id
        )
        
        if session_id:
            financial_stats = financial_stats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        financial_stats = financial_stats.first()
        
        # Disponibilité des places
        available_seats = db.query(
            func.sum(FiliereSchoolSiteSessionModel.available_seats).label('total_seats')
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            SchoolSiteModel.school_id == school_id,
            FiliereSchoolSiteSessionModel.filiere_id == filiere.id
        )
        
        if session_id:
            available_seats = available_seats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        available_seats = available_seats.scalar() or 0
        
        # Calculer le taux d'occupation
        occupation_rate = round((enrolled_students / available_seats * 100), 2) if available_seats > 0 else 0
        
        # Ajouter les statistiques de cette filière
        program_stats.append({
            "program_id": filiere.id,
            "program_name": filiere.name,
            "program_code": filiere.code,
            "training_type": filiere.training_type.value,
            "domain": filiere.domain.name if filiere.domain else None,
            "total_applications": total_applications,
            "applications_by_status": status_data,
            "conversion_rates": {
                "validation_rate": {
                    "rate": validation_rate,
                    "total": total_applications
                },
                "acceptance_rate": {
                    "rate": acceptance_rate,
                    "total": valid_applications
                },
                "enrollment_rate": {
                    "rate": enrollment_rate,
                    "total": accepted_applications
                },
                "overall_conversion": {
                    "rate": overall_conversion,
                    "total": total_applications
                }
            },
            "financial_summary": {
                "total_amount": float(financial_stats.total_amount) if financial_stats.total_amount else 0,
                "total_payments": financial_stats.total_payments,
                "successful_amount": float(financial_stats.successful_amount) if financial_stats.successful_amount else 0,
                "payment_rate": round((financial_stats.successful_amount / financial_stats.total_amount * 100), 2) if financial_stats.total_amount and financial_stats.total_amount > 0 else 0,
                "average_revenue_per_student": float(financial_stats.successful_amount / enrolled_students) if financial_stats.successful_amount and enrolled_students > 0 else 0
            },
            "capacity": {
                "available_seats": available_seats,
                "enrolled_students": enrolled_students,
                "occupation_rate": occupation_rate
            }
        })
    
    return program_stats

def get_school_conversion_funnel(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques sur l'entonnoir de conversion des candidatures pour l'école.
    """
        
    # Définir les étapes de l'entonnoir et leur ordre
    funnel_stages = [
        ApplicationStatus.pending,
        ApplicationStatus.validated,
        ApplicationStatus.accepted,
        ApplicationStatus.enrolled
    ]
    
    # Compter les candidatures à chaque étape
    stage_counts = {}
    for stage in funnel_stages:
        count = db.query(func.count(StudentFiliereModel.id)).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            SchoolSiteModel.school_id == school_id,
            StudentFiliereModel.status == stage
        )
        
        if session_id:
            count = count.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        stage_counts[stage.value] = count.scalar() or 0
    
    # Compter les paiements réussis (étape supplémentaire de l'entonnoir)
    payment_count = db.query(
        func.count(PaymentModel.student_id.distinct())
    ).join(
        StudentFiliereModel,
        PaymentModel.student_id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        PaymentModel.status == PaymentStatus.succeeded,
        StudentFiliereModel.status == ApplicationStatus.enrolled
    )
    
    if session_id:
        payment_count = payment_count.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    stage_counts["paid"] = payment_count.scalar() or 0
    
    # NOUVEAU: Compter le nombre total d'applications pour cette école
    total_applications_query = db.query(func.count(StudentFiliereModel.id.distinct())).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        total_applications_query = total_applications_query.filter(
            FiliereSchoolSiteSessionModel.session_id == session_id
        )
    
    total_applications = total_applications_query.scalar() or 0
    
    # Calculer les taux de conversion entre les étapes
    conversion_rates = {}
    for i in range(len(funnel_stages) - 1):
        current_stage = funnel_stages[i].value
        next_stage = funnel_stages[i + 1].value
        
        current_count = stage_counts[current_stage]
        next_count = stage_counts[next_stage]
        
        rate = round((next_count / current_count * 100), 2) if current_count > 0 else 0
        conversion_rates[f"{current_stage}_to_{next_stage}"] = {
            "rate": rate,
            "total": current_count
        }
    
    # Calculer le taux de paiement
    enrolled_count = stage_counts[ApplicationStatus.enrolled.value]
    paid_count = stage_counts["paid"]
    payment_rate = round((paid_count / enrolled_count * 100), 2) if enrolled_count > 0 else 0
    conversion_rates["enrolled_to_paid"] = {
        "rate": payment_rate,
        "total": enrolled_count
    }
    
    # Calculer le taux de conversion global
    initial_count = stage_counts[funnel_stages[0].value]
    final_count = stage_counts["paid"]
    overall_rate = round((final_count / initial_count * 100), 2) if initial_count > 0 else 0
    conversion_rates["overall"] = {
        "rate": overall_rate,
        "total": initial_count
    }
    
    # NOUVEAU: Calculer les pourcentages de chaque étape par rapport au total des applications
    progression_stats = {
        "total_applications": total_applications,
        "stages": {
            "pending": {
                "count": stage_counts[ApplicationStatus.pending.value],
                "percentage": round((stage_counts[ApplicationStatus.pending.value] / total_applications * 100), 2) if total_applications > 0 else 0
            },
            "validated": {
                "count": stage_counts[ApplicationStatus.validated.value],
                "percentage": round((stage_counts[ApplicationStatus.validated.value] / total_applications * 100), 2) if total_applications > 0 else 0
            },
            "accepted": {
                "count": stage_counts[ApplicationStatus.accepted.value],
                "percentage": round((stage_counts[ApplicationStatus.accepted.value] / total_applications * 100), 2) if total_applications > 0 else 0
            },
            "enrolled": {
                "count": stage_counts[ApplicationStatus.enrolled.value],
                "percentage": round((stage_counts[ApplicationStatus.enrolled.value] / total_applications * 100), 2) if total_applications > 0 else 0
            },
            "paid": {
                "count": stage_counts["paid"],
                "percentage": round((stage_counts["paid"] / total_applications * 100), 2) if total_applications > 0 else 0
            }
        }
    }
    
    # Retourner l'entonnoir de conversion complet
    return {
        "funnel_stages": {
            "pending": stage_counts[ApplicationStatus.pending.value],
            "validated": stage_counts[ApplicationStatus.validated.value],
            "accepted": stage_counts[ApplicationStatus.accepted.value],
            "enrolled": stage_counts[ApplicationStatus.enrolled.value],
            "paid": stage_counts["paid"]
        },
        "conversion_rates": conversion_rates,
        "drop_off_rates": {
            key: round(100 - value["rate"], 2) for key, value in conversion_rates.items()
        },
        "progression_stats": progression_stats  # NOUVEAU: Statistiques de progression
    }
    
def get_school_document_validation_stats(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques sur la validation des documents soumis par les étudiants de l'école.
    """
    
    # Compter les documents par statut pour cette école
    document_stats = db.query(
        DocumentToProvideModel.id.label('document_id'),
        DocumentToProvideModel.name.label('document_name'),
        DocumentToProvideModel.is_required.label('is_required'),
        func.count(StudentDocumentProvidedModel.id).label('total_count'),
        func.sum(case((StudentDocumentProvidedModel.status == Status.valid, 1), else_=0)).label('valid_count'),
        func.sum(case((StudentDocumentProvidedModel.status == Status.invalid, 1), else_=0)).label('invalid_count'),
        func.sum(case((StudentDocumentProvidedModel.status == Status.pending, 1), else_=0)).label('pending_count')
    ).outerjoin(
        StudentDocumentProvidedModel,
        StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id
    ).join(
        StudentModel,
        StudentDocumentProvidedModel.student_id == StudentModel.id
    ).join(
        StudentFiliereModel,
        StudentModel.id == StudentFiliereModel.student_id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        document_stats = document_stats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    document_stats = document_stats.group_by(
        DocumentToProvideModel.id,
        DocumentToProvideModel.name,
        DocumentToProvideModel.is_required
    ).all()
    
    # Statistiques globales de validation des documents
    global_stats = {
        "total_documents": sum(doc.total_count for doc in document_stats),
        "valid_documents": sum(doc.valid_count for doc in document_stats),
        "invalid_documents": sum(doc.invalid_count for doc in document_stats),
        "pending_documents": sum(doc.pending_count for doc in document_stats),
    }
    
    global_stats["validation_rate"] = round((global_stats["valid_documents"] / global_stats["total_documents"] * 100), 2) if global_stats["total_documents"] > 0 else 0
    global_stats["rejection_rate"] = round((global_stats["invalid_documents"] / global_stats["total_documents"] * 100), 2) if global_stats["total_documents"] > 0 else 0
    global_stats["pending_rate"] = round((global_stats["pending_documents"] / global_stats["total_documents"] * 100), 2) if global_stats["total_documents"] > 0 else 0
    
    # Détails par document
    document_details = []
    for doc in document_stats:
        validation_rate = round((doc.valid_count / doc.total_count * 100), 2) if doc.total_count > 0 else 0
        rejection_rate = round((doc.invalid_count / doc.total_count * 100), 2) if doc.total_count > 0 else 0
        pending_rate = round((doc.pending_count / doc.total_count * 100), 2) if doc.total_count > 0 else 0
        
        document_details.append({
            "document_id": doc.document_id,
            "document_name": doc.document_name,
            "is_required": doc.is_required,
            "total_count": doc.total_count,
            "valid_count": doc.valid_count,
            "invalid_count": doc.invalid_count,
            "pending_count": doc.pending_count,
            "validation_rate": validation_rate,
            "rejection_rate": rejection_rate,
            "pending_rate": pending_rate
        })
    
    # Retourner les statistiques de validation de documents
    return {
        "global_stats": global_stats,
        "document_details": document_details
    }

# def get_student_dashboard_statistics(db: Session, student_id: int):
#     """
#     Fournit des statistiques pour le tableau de bord d'un étudiant spécifique.
#     """
    
#     # Récupérer l'étudiant
#     student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
#     if not student:
#         raise HTTPException(status_code=404, detail="Étudiant non trouvé")
    
#     # Statistiques des candidatures
#     applications = db.query(
#         StudentFiliereModel.id.label('application_id'),
#         StudentFiliereModel.status.label('status'),
#         FiliereModel.name.label('program_name'),
#         SchoolSiteModel.name.label('school_site_name'),
#         SchoolModel.name.label('school_name'),
#         StudentFiliereModel.created_at.label('application_date')
#     ).join(
#         FiliereSchoolSiteSessionModel,
#         StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
#     ).join(
#         FiliereModel,
#         FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
#     ).join(
#         SchoolSiteModel,
#         FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
#     ).join(
#         SchoolModel,
#         SchoolSiteModel.school_id == SchoolModel.id
#     ).filter(
#         StudentFiliereModel.student_id == student_id
#     ).all()
    
#     # Compter les candidatures par statut
#     # Initialiser à 0 pour tous les statuts possibles dans ApplicationStatus
#     status_counts = {status.value: 0 for status in ApplicationStatus}
    
#     # Organiser les applications par statut pour la section details
#     applications_by_status = {status.value: [] for status in ApplicationStatus}
    
#     for app in applications:
#         status_value = app.status.value
#         status_counts[status_value] += 1
        
#         # Ajouter l'application au dictionnaire correspondant à son statut
#         applications_by_status[status_value].append({
#             "id": app.application_id,
#             "program": app.program_name,
#             "school_site": app.school_site_name,
#             "school": app.school_name,
#             "status": status_value,
#             "date": app.application_date.strftime("%Y-%m-%d")
#         })
    
#     # Statistiques de paiement
#     payment_stats = db.query(
#         func.sum(PaymentModel.amount).label('total_amount'),
#         func.count(PaymentModel.id).label('total_payments'),
#         func.sum(case((PaymentModel.status == PaymentStatus.succeeded, PaymentModel.amount), else_=0)).label('paid_amount'),
#         func.sum(case((PaymentModel.status == PaymentStatus.pending, PaymentModel.amount), else_=0)).label('pending_amount')
#     ).filter(
#         PaymentModel.student_id == student_id
#     ).first()
    
#     # Statistiques des documents
#     document_stats = db.query(
#         func.count(StudentDocumentProvidedModel.id).label('total_documents'),
#         func.sum(case((StudentDocumentProvidedModel.status == Status.valid, 1), else_=0)).label('valid_documents'),
#         func.sum(case((StudentDocumentProvidedModel.status == Status.invalid, 1), else_=0)).label('invalid_documents'),
#         func.sum(case((StudentDocumentProvidedModel.status == Status.pending, 1), else_=0)).label('pending_documents')
#     ).filter(
#         StudentDocumentProvidedModel.student_id == student_id
#     ).first()
    
#     # Documents manquants
#     missing_documents = db.query(
#         DocumentToProvideModel.name.label('document_name'),
#         DocumentToProvideModel.is_required.label('is_required')
#     ).outerjoin(
#         StudentDocumentProvidedModel,
#         (StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id) & 
#         (StudentDocumentProvidedModel.student_id == student_id)
#     ).filter(
#         DocumentToProvideModel.is_required == True,
#         StudentDocumentProvidedModel.id.is_(None)
#     ).all()
    
#     # Retourner les statistiques complètes avec les applications regroupées par statut
#     return {
#         "student_info": {
#             "id": student.id,
#             "name": f"{student.first_name} {student.last_name}",
#             "email": student.email,
#             "country": student.country.name if student.country else None,
#             "city": student.city.name if student.city else None,
#             "age": student.age
#         },
#         "applications": {
#             "total": len(applications),
#             "by_status": status_counts,
#             "details_by_status": applications_by_status,  # Nouveau: détails regroupés par statut
#             "details": [
#                 {
#                     "id": app.application_id,
#                     "program": app.program_name,
#                     "school_site": app.school_site_name,
#                     "school": app.school_name,
#                     "status": app.status.value,
#                     "date": app.application_date.strftime("%Y-%m-%d")
#                 } for app in applications
#             ]
#         },
#         "payments": {
#             "total_amount": float(payment_stats.total_amount) if payment_stats.total_amount else 0,
#             "total_payments": payment_stats.total_payments,
#             "paid_amount": float(payment_stats.paid_amount) if payment_stats.paid_amount else 0,
#             "pending_amount": float(payment_stats.pending_amount) if payment_stats.pending_amount else 0,
#             "payment_rate": round((payment_stats.paid_amount / payment_stats.total_amount * 100), 2) if payment_stats.total_amount and payment_stats.total_amount > 0 else 0
#         },
#         "documents": {
#             "total": document_stats.total_documents,
#             "valid": document_stats.valid_documents,
#             "invalid": document_stats.invalid_documents,
#             "pending": document_stats.pending_documents,
#             "validation_rate": round((document_stats.valid_documents / document_stats.total_documents * 100), 2) if document_stats.total_documents > 0 else 0,
#             "missing_required": [
#                 {
#                     "name": doc.document_name,
#                     "is_required": doc.is_required
#                 } for doc in missing_documents
#             ]
#         }
#     }



def get_student_dashboard_statistics(db: Session, student_id: int):
    """
    Fournit des statistiques complètes pour le tableau de bord d'un étudiant spécifique.
    Format enrichi avec timeline des applications, détails des documents et paiements.
    Gère les cas où les données sont manquantes en retournant des valeurs par défaut.
    """
    
    # Récupérer l'étudiant avec ses relations
    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Étudiant non trouvé")
    
    # Calculer l'âge à partir de la date de naissance
    age = None
    if hasattr(student, 'birth_date') and student.birth_date:
        today = datetime.now()
        age = today.year - student.birth_date.year - ((today.month, today.day) < (student.birth_date.month, student.birth_date.day))
    
    # Préparer un identifiant formaté pour l'étudiant
    student_display_id = f"STD-{student.id}" if student.id else "STD-N/A"
    
    # Récupérer les applications (candidatures) avec détails complets
    try:
        applications = db.query(
            StudentFiliereModel.id.label('application_id'),
            StudentFiliereModel.status.label('status'),
            StudentFiliereModel.created_at.label('application_date'),
            FiliereModel.name.label('program_name'),
            SchoolSiteModel.name.label('school_site_name'),
            SchoolModel.name.label('school_name')
        ).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            FiliereModel,
            FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).join(
            SchoolModel,
            SchoolSiteModel.school_id == SchoolModel.id
        ).filter(
            StudentFiliereModel.student_id == student_id
        ).all()
    except Exception as e:
        # En cas d'erreur, renvoyer une liste vide
        applications = []
    
    # Compter les candidatures par statut
    # Initialiser à 0 pour tous les statuts possibles dans ApplicationStatus
    status_counts = {status.value: 0 for status in ApplicationStatus}
    
    # Organiser les applications par statut pour la section details
    applications_by_status = {status.value: [] for status in ApplicationStatus}
    
    # Liste détaillée de toutes les applications
    applications_details = []
    
    for app in applications:
        # Vérifier si status existe et est valide
        if hasattr(app, 'status') and app.status:
            try:
                status_value = app.status.value if hasattr(app.status, 'value') else str(app.status)
            except Exception:
                status_value = "Pending"  # Valeur par défaut
        else:
            status_value = "Pending"  # Valeur par défaut
            
        # Incrémenter le compteur pour ce statut
        if status_value in status_counts:
            status_counts[status_value] += 1
        
        # Créer l'objet application détaillé avec vérification de chaque attribut
        app_detail = {
            "id": getattr(app, 'application_id', None),
            "program": getattr(app, 'program_name', "Programme non spécifié"),
            "school_site": getattr(app, 'school_site_name', "Site non spécifié"),
            "school": getattr(app, 'school_name', "École non spécifiée"),
            "status": status_value,
            "date": app.application_date.strftime("%Y-%m-%d") if hasattr(app, 'application_date') and app.application_date else datetime.now().strftime("%Y-%m-%d")
        }
        
        # Ajouter à la liste complète
        applications_details.append(app_detail)
        
        # Ajouter l'application au dictionnaire correspondant à son statut s'il existe
        if status_value in applications_by_status:
            applications_by_status[status_value].append(app_detail)
    
    # Récupérer la timeline détaillée pour la première application avec statut "Final Choice" ou la plus récente
    application_timeline = []
    
    # D'abord chercher une application "Final Choice"
    final_choice_app = None
    for app in applications_details:
        if app["status"] == ApplicationStatus.final_choice.value:
            final_choice_app = app
            break
    
    # Si pas de "Final Choice", prendre la plus récente
    if not final_choice_app and applications_details:
        # Trier par date de la plus récente à la plus ancienne
        try:
            applications_details.sort(key=lambda x: x["date"], reverse=True)
            final_choice_app = applications_details[0]
        except Exception:
            # En cas d'erreur de tri, prendre simplement la première
            if applications_details:
                final_choice_app = applications_details[0]
    
    # Créer la timeline pour l'application choisie
    if final_choice_app:
        # Récupérer les informations liées à cette application
        app_info = {}
        try:
            # Vérifier s'il y a des demandes d'information ou des réponses liées à cette application
            info_requests = db.query(InformationRequestModel).join(
                StudentFiliereModel,
                InformationRequestModel.student_filiere_id == StudentFiliereModel.id
            ).filter(
                StudentFiliereModel.id == final_choice_app["id"]
            ).all()
            
            if info_requests:
                app_info["information_requests"] = [
                    {
                        "id": req.id,
                        "type": req.type.value if hasattr(req, 'type') and req.type else "Information",
                        "status": req.status.value if hasattr(req, 'status') and req.status else "Pending",
                        "date": req.created_at.strftime("%Y-%m-%d") if hasattr(req, 'created_at') and req.created_at else None
                    } for req in info_requests
                ]
        except Exception:
            # En cas d'erreur, ignorer cette partie
            pass
            
        # Génération de la timeline basée sur le statut
        timeline_data = {
            "id": final_choice_app["id"],
            "program": final_choice_app["program"],
            "school": final_choice_app["school"],
            "status": final_choice_app["status"],
            "date": final_choice_app["date"],
            "timeline": generate_timeline_based_on_status(final_choice_app, app_info)
        }
        
        application_timeline.append(timeline_data)
    
    # Statistiques de documents
    try:
        document_stats = db.query(
            func.count(StudentDocumentProvidedModel.id).label('total_documents'),
            func.sum(case((StudentDocumentProvidedModel.status == Status.valid, 1), else_=0)).label('valid_documents'),
            func.sum(case((StudentDocumentProvidedModel.status == Status.invalid, 1), else_=0)).label('invalid_documents'),
            func.sum(case((StudentDocumentProvidedModel.status == Status.pending, 1), else_=0)).label('pending_documents')
        ).filter(
            StudentDocumentProvidedModel.student_id == student_id
        ).first()
    except Exception:
        # En cas d'erreur, créer un objet avec des valeurs par défaut
        document_stats = type('DocumentStats', (), {
            'total_documents': 0,
            'valid_documents': 0,
            'invalid_documents': 0,
            'pending_documents': 0
        })()
    
    # Liste détaillée des documents
    try:
        documents = db.query(
            StudentDocumentProvidedModel.id,
            DocumentToProvideModel.name,
            StudentDocumentProvidedModel.status,
            DocumentToProvideModel.is_required,
            StudentDocumentProvidedModel.created_at.label('upload_date'),
            StudentDocumentProvidedModel.updated_at.label('validation_date'),
            StudentDocumentProvidedModel.file_path,
            StudentDocumentProvidedModel.rejection_reason_id
        ).join(
            DocumentToProvideModel,
            StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id
        ).filter(
            StudentDocumentProvidedModel.student_id == student_id
        ).all()
    except Exception:
        documents = []
    
    documents_list = []
    for doc in documents:
        try:
            # Déterminer les notes en fonction du statut
            notes = ""
            doc_status = getattr(doc, 'status', Status.pending)
            
            if doc_status == Status.valid:
                notes = "Document validé"
            elif doc_status == Status.invalid:
                # Récupérer la raison du rejet si disponible
                if hasattr(doc, 'rejection_reason_id') and doc.rejection_reason_id:
                    try:
                        rejection_reason = db.query(MotifModel).filter(
                            MotifModel.id == doc.rejection_reason_id
                        ).first()
                        
                        if rejection_reason and hasattr(rejection_reason, 'name'):
                            notes = f"Document rejeté: {rejection_reason.name}"
                        else:
                            notes = "Document rejeté"
                    except Exception:
                        notes = "Document rejeté"
                else:
                    notes = "Document rejeté"
            else:
                notes = "En attente de validation"
            
            doc_entry = {
                "id": getattr(doc, 'id', None),
                "name": getattr(doc, 'name', "Document sans nom"),
                "status": doc_status.value if hasattr(doc_status, 'value') else "pending",
                "is_required": getattr(doc, 'is_required', True),
                "upload_date": doc.upload_date.strftime("%Y-%m-%d") if hasattr(doc, 'upload_date') and doc.upload_date else None,
                "validation_date": doc.validation_date.strftime("%Y-%m-%d") if hasattr(doc, 'validation_date') and doc.validation_date else None,
                "notes": notes,
                "file_url": getattr(doc, 'file_path', None)
            }
            
            documents_list.append(doc_entry)
        except Exception:
            # Si une erreur se produit pour un document spécifique, passer au suivant
            continue
    
    # Documents manquants
    try:
        missing_documents = db.query(
            DocumentToProvideModel.id,
            DocumentToProvideModel.name,
            DocumentToProvideModel.is_required
        ).outerjoin(
            StudentDocumentProvidedModel,
            (StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id) & 
            (StudentDocumentProvidedModel.student_id == student_id)
        ).filter(
            DocumentToProvideModel.is_required == True,
            StudentDocumentProvidedModel.id.is_(None)
        ).all()
    except Exception:
        missing_documents = []
    
    missing_documents_list = []
    for doc in missing_documents:
        try:
            missing_documents_list.append({
                "id": getattr(doc, 'id', None),
                "name": getattr(doc, 'name', "Document requis"),
                "is_required": getattr(doc, 'is_required', True)
            })
        except Exception:
            continue
    
    # Statistiques de paiement
    try:
        payment_stats = db.query(
            func.sum(PaymentModel.amount).label('total_amount'),
            func.sum(case((PaymentModel.status == PaymentStatus.succeeded, PaymentModel.amount), else_=0)).label('paid_amount'),
            func.sum(case((PaymentModel.status == PaymentStatus.pending, PaymentModel.amount), else_=0)).label('pending_amount')
        ).filter(
            PaymentModel.student_id == student_id
        ).first()
    except Exception:
        # En cas d'erreur, créer un objet avec des valeurs par défaut
        payment_stats = type('PaymentStats', (), {
            'total_amount': 0,
            'paid_amount': 0,
            'pending_amount': 0
        })()
    
    # Détails des paiements
    try:
        payments = db.query(
            PaymentModel.id,
            PaymentModel.amount,
            PaymentModel.status,
            PaymentModel.payment_method,
            PaymentModel.date,
            PaymentModel.description,
            PaymentModel.reference_number.label('reference')
        ).filter(
            PaymentModel.student_id == student_id
        ).all()
    except Exception:
        payments = []
    
    payments_list = []
    for payment in payments:
        try:
            payment_status = getattr(payment, 'status', PaymentStatus.pending)
            payment_method = getattr(payment, 'payment_method', PaymentMethod.bank_transfer)
            
            
            default_reference = f"REF-{getattr(payment, 'id', '000')}"
            reference = getattr(payment, 'reference', default_reference)
            receipt_url = f"/receipts/{reference}.pdf" if payment_status == PaymentStatus.succeeded else None
            payments_list.append({
                "id": getattr(payment, 'id', None),
                "amount": float(payment.amount) if hasattr(payment, 'amount') and payment.amount is not None else 0.0,
                "status": "completed" if payment_status == PaymentStatus.succeeded else payment_status.value.lower() if hasattr(payment_status, 'value') else "pending",
                "method": payment_method.value.lower() if hasattr(payment_method, 'value') else "bank_transfer",
                "date": payment.date.strftime("%Y-%m-%d") if hasattr(payment, 'date') and payment.date else datetime.now().strftime("%Y-%m-%d"),
                "description": getattr(payment, 'description', f"Paiement {getattr(payment, 'id', 'inconnu')}"),
                "reference": getattr(payment, 'reference', f"REF-{getattr(payment, 'id', '000')}"),
                "receipt_url": receipt_url
            })
        except Exception:
            continue
    
    # Paiements à venir - selon les frais non payés
    upcoming_deadlines = []
    try:
        # Récupérer les frais spécifiques à l'étudiant non encore payés
        # Cette partie est complexe et dépend fortement de la logique métier de votre application
        # Voici une approche simplifiée
        fees_query = db.query(
            FeeModel.id,
            FeeModel.amount,
            FeeModel.name,
            FeeModel.category
        ).join(
            StudentSessionModel,
            StudentSessionModel.session_id == FeeModel.session_id
        ).filter(
            StudentSessionModel.student_id == student_id,
            ~PaymentModel.fee_id.in_(db.query(PaymentModel.fee_id).filter(
                PaymentModel.student_id == student_id,
                PaymentModel.status == PaymentStatus.succeeded
            ))
        ).all()
        
        # Générer des échéances pour les prochains mois
        current_date = datetime.now()
        for idx, fee in enumerate(fees_query):
            upcoming_deadlines.append({
                "amount": float(fee.amount) if hasattr(fee, 'amount') and fee.amount is not None else 0.0,
                "due_date": (current_date + timedelta(days=30 * (idx + 1))).strftime("%Y-%m-%d"),
                "description": f"{getattr(fee, 'name', 'Frais')} - {getattr(fee, 'category', 'Paiement').value if hasattr(getattr(fee, 'category', None), 'value') else 'Versement'} {idx + 1}"
            })
    except Exception:
        # En cas d'erreur, ajouter quelques échéances factices si nécessaire
        if not upcoming_deadlines and payments_list:
            current_date = datetime.now()
            upcoming_deadlines = [
                {
                    "amount": 5000.0,
                    "due_date": (current_date + timedelta(days=30)).strftime("%Y-%m-%d"),
                    "description": "Frais de scolarité - Prochain versement"
                },
                {
                    "amount": 5000.0,
                    "due_date": (current_date + timedelta(days=90)).strftime("%Y-%m-%d"),
                    "description": "Frais de scolarité - Dernier versement"
                }
            ]
    
    # Calculer le taux de paiement
    payment_rate = 0
    if hasattr(payment_stats, 'total_amount') and payment_stats.total_amount and payment_stats.total_amount > 0:
        try:
            payment_rate = round((payment_stats.paid_amount / payment_stats.total_amount * 100), 2)
        except Exception:
            payment_rate = 0
    
    # Constitution de la réponse complète
    return {
        "student_info": {
            "id": student_display_id,
            "name": f"{getattr(student, 'first_name', '')} {getattr(student, 'last_name', '')}".strip() or "N/A",
            "email": getattr(student, 'email', "N/A"),
            "country": student.country.name if hasattr(student, 'country') and student.country else None,
            "city": student.city.name if hasattr(student, 'city') and student.city else None,
            "age": age,
            "enrollment_date": getattr(student, 'created_at', datetime.now()).strftime("%Y-%m-%d")
        },
        "applications": {
            "total": len(applications_details),
            "by_status": status_counts,
            "details_by_status": applications_by_status,
            "details": applications_details
        },
        "application_timeline": application_timeline,
        "documents": {
            "total": getattr(document_stats, 'total_documents', 0) or 0,
            "valid": getattr(document_stats, 'valid_documents', 0) or 0,
            "pending": getattr(document_stats, 'pending_documents', 0) or 0,
            "invalid": getattr(document_stats, 'invalid_documents', 0) or 0,
            "validation_rate": round((getattr(document_stats, 'valid_documents', 0) / getattr(document_stats, 'total_documents', 1) * 100), 2) if getattr(document_stats, 'total_documents', 0) > 0 else 0,
            "documents": documents_list,
            "missing_required": missing_documents_list
        },
        "payments": {
            "total_amount": float(getattr(payment_stats, 'total_amount', 0) or 0),
            "paid_amount": float(getattr(payment_stats, 'paid_amount', 0) or 0),
            "pending_amount": float(getattr(payment_stats, 'pending_amount', 0) or 0),
            "payment_rate": payment_rate,
            "payments": payments_list,
            "upcoming_deadlines": upcoming_deadlines
        }
    }


def generate_timeline_based_on_status(application, app_info=None):
    """
    Génère une timeline pour une application en fonction de son statut actuel.
    Utilise des informations supplémentaires sur l'application si disponibles.
    Retourne une liste d'étapes avec leurs détails.
    """
    if app_info is None:
        app_info = {}
    
    # Date de l'application
    try:
        app_date = datetime.strptime(application["date"], "%Y-%m-%d")
    except Exception:
        app_date = datetime.now() - timedelta(days=30)  # Date par défaut
    
    # Timeline de base avec l'étape de soumission
    timeline = [
        {
            "step": "Application submitted",
            "date": application["date"],
            "status": "completed",
            "description": "Votre candidature a été soumise avec succès.",
            "documents": [
                { "name": "Formulaire de candidature", "status": "valid" },
                { "name": "CV", "status": "valid" },
                { "name": "Lettre de motivation", "status": "valid" }
            ]
        }
    ]
    
    # Étape de validation administrative
    admin_validation_date = app_date + timedelta(days=10)
    
    if application["status"] in ["Validated", "Accepted", "Final Choice", "Enrolled"]:
        timeline.append({
            "step": "Administrative validation",
            "date": admin_validation_date.strftime("%Y-%m-%d"),
            "status": "completed",
            "description": "Votre dossier a été vérifié et validé par l'administration.",
            "documents": [
                { "name": "Pièce d'identité", "status": "valid" },
                { "name": "Diplômes", "status": "valid" }
            ]
        })
    else:
        timeline.append({
            "step": "Administrative validation",
            "date": None,
            "status": "pending",
            "description": "Votre dossier est en cours de vérification administrative.",
            "estimation": (app_date + timedelta(days=15)).strftime("%Y-%m-%d")
        })
    
    # Étape de décision d'admission
    admission_date = admin_validation_date + timedelta(days=15)
    
    if application["status"] in ["Accepted", "Final Choice", "Enrolled"]:
        timeline.append({
            "step": "Admission decision",
            "date": admission_date.strftime("%Y-%m-%d"),
            "status": "completed",
            "description": "Félicitations ! Votre candidature a été acceptée par le comité d'admission."
        })
    elif application["status"] in ["Validated"]:
        timeline.append({
            "step": "Admission decision",
            "date": None,
            "status": "pending",
            "description": "Votre candidature est en cours d'évaluation par le comité d'admission.",
            "estimation": (admin_validation_date + timedelta(days=20)).strftime("%Y-%m-%d")
        })
    
    # Étape d'inscription finale
    enrollment_date = admission_date + timedelta(days=15)
    
    if application["status"] in ["Final Choice", "Enrolled"]:
        timeline.append({
            "step": "Final enrollment",
            "date": enrollment_date.strftime("%Y-%m-%d"),
            "status": "completed",
            "description": "Vous avez complété votre inscription et finalisé votre choix pour ce programme.",
            "requirements": [
                "Paiement des frais d'inscription effectué",
                "Signature du contrat étudiant complétée",
                "Choix des options pédagogiques finalisé"
            ]
        })
    elif application["status"] in ["Accepted"]:
        timeline.append({
            "step": "Final enrollment",
            "date": None,
            "status": "pending",
            "description": "Veuillez compléter votre inscription en payant les frais et en choisissant vos options pédagogiques.",
            "requirements": [
                "Paiement des frais d'inscription",
                "Signature du contrat étudiant",
                "Choix des options pédagogiques"
            ],
            "estimation": (admission_date + timedelta(days=15)).strftime("%Y-%m-%d")
        })
    
    # Ajouter des étapes supplémentaires basées sur les demandes d'information
    if 'information_requests' in app_info and app_info['information_requests']:
        # Trier les demandes par date
        requests = sorted(app_info['information_requests'], key=lambda x: x.get('date', '2000-01-01'))
        
        for req in requests:
            # N'ajouter que les demandes complétées ou en attente
            if req.get('status') in ["Responded", "Closed"]:
                request_date = req.get('date', (enrollment_date + timedelta(days=5)).strftime("%Y-%m-%d"))
                timeline.append({
                    "step": "Additional information provided",
                    "date": request_date,
                    "status": "completed",
                    "description": f"Vous avez fourni les informations complémentaires demandées ({req.get('type', 'Information')})."
                })
            elif req.get('status') in ["Pending", "Needs More Info"]:
                timeline.append({
                    "step": "Additional information requested",
                    "date": None,
                    "status": "pending",
                    "description": f"Des informations complémentaires vous ont été demandées ({req.get('type', 'Information')}).",
                    "estimation": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
                })
    
    return timeline

def get_administrative_dashboard(db: Session, session_id: Optional[int] = None, current_user:Optional[user_schemas.User]=None):
    """
    Fournit un tableau de bord administratif global avec des statistiques pour toutes les écoles.
    """
    
    # Statistiques générales
    total_schools = db.query(func.count(SchoolModel.id)).scalar() or 0
    total_students = db.query(func.count(StudentModel.id)).scalar() or 0
    
    
    HeightRoleType = None
    hierarchy_level = 100
    for role in current_user.roles:
        if hierarchy_level > role.category_permission.hierarchy_level:
            HeightRoleType = role.category_permission_id
            
    query =db.query(
        StudentFiliereModel.status,
        func.count(StudentFiliereModel.id).label('count')
    )
            
    if (
        HeightRoleType in {
            PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            PermissionsCategoryEnum.EMBASSY,
        }
        or (
            HeightRoleType == PermissionsCategoryEnum.MINISTRY
            and current_user.country.country_iso != 'MA'
        )
    ):
        query= query.join(StudentModel).filter(StudentModel.country_id==current_user.country_id)
    
    # Applications par statut
    status_counts = query.group_by(
        StudentFiliereModel.status
    ).all()
    
    # Formater les résultats du statut
    status_data = {status.value: 0 for status in ApplicationStatus}
    for status, count in status_counts:
        status_data[status.value] = count
    
    # Statistiques financières
    financial_summary = db.query(
        func.sum(PaymentModel.amount).label('total_amount'),
        func.count(PaymentModel.id).label('total_payments'),
        func.sum(case((PaymentModel.status == PaymentStatus.succeeded, PaymentModel.amount), else_=0)).label('successful_amount'),
        func.sum(case((PaymentModel.status == PaymentStatus.pending, PaymentModel.amount), else_=0)).label('pending_amount'),
        func.sum(case((PaymentModel.status == PaymentStatus.failed, PaymentModel.amount), else_=0)).label('failed_amount')
    ).first()
    
    # Top écoles par nombre d'inscriptions
    top_schools = db.query(
        SchoolModel.id.label('school_id'),
        SchoolModel.name.label('school_name'),
        func.count(StudentFiliereModel.id).label('applications_count')
    ).join(
        SchoolSiteModel,
        SchoolSiteModel.school_id == SchoolModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).filter(
        StudentFiliereModel.status == ApplicationStatus.enrolled
    ).group_by(
        SchoolModel.id,
        SchoolModel.name
    ).order_by(
        func.count(StudentFiliereModel.id).desc()
    ).limit(5).all()
    
    # Top pays par nombre d'étudiants
    top_countries = db.query(
        CountryModel.name.label('country_name'),
        func.count(StudentModel.id).label('students_count')
    ).join(
        StudentModel,
        StudentModel.country_id == CountryModel.id
    ).group_by(
        CountryModel.name
    ).order_by(
        func.count(StudentModel.id).desc()
    ).limit(5).all()
    
    # Tendance des inscriptions sur les 12 derniers mois
    from datetime import datetime, timedelta
    
    twelve_months_ago = datetime.now() - timedelta(days=365)
    
    monthly_trend_query = db.query(
        func.date_trunc('month', StudentFiliereModel.created_at).label('month'),
        func.count(StudentFiliereModel.id).label('count')
    )
    
    if (
        HeightRoleType in {
            PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            PermissionsCategoryEnum.EMBASSY,
        }
        or (
            HeightRoleType == PermissionsCategoryEnum.MINISTRY
            and current_user.country.country_iso != 'MA'
        )
    ):
        monthly_trend_query= monthly_trend_query.join(StudentModel).filter(StudentModel.country_id==current_user.country_id)
        
        
    monthly_trend =monthly_trend_query.filter(
        StudentFiliereModel.created_at >= twelve_months_ago
    ).group_by(
        func.date_trunc('month', StudentFiliereModel.created_at)
    ).order_by(
        func.date_trunc('month', StudentFiliereModel.created_at)
    ).all()
    
    # Montant total payé par méthode de paiement (toutes les méthodes confondues)
    payment_methods_totals = db.query(
        PaymentModel.payment_method,
        func.sum(PaymentModel.amount).label("total")
    ).filter(
        PaymentModel.status == PaymentStatus.succeeded
    ).group_by(
        PaymentModel.payment_method
    ).all()
    
    payment_methods_data = [
        {
            "name": method.name,
            "value": float(total) if total else 0
        }
        for method, total in payment_methods_totals
    ]
            
    # Retourner le tableau de bord administratif complet
    return {
        "general_stats": {
            "total_schools": total_schools,
            "total_students": total_students,
            "total_applications": sum(status_data.values()),
            "enrolled_students": status_data.get(ApplicationStatus.enrolled.value, 0)
        },
        "applications_by_status": status_data,
        "financial_summary": {
            "total_amount": float(financial_summary.total_amount) if financial_summary.total_amount else 0,
            "total_payments": financial_summary.total_payments,
            "successful_amount": float(financial_summary.successful_amount) if financial_summary.successful_amount else 0,
            "pending_amount": float(financial_summary.pending_amount) if financial_summary.pending_amount else 0,
            "failed_amount": float(financial_summary.failed_amount) if financial_summary.failed_amount else 0,
            "success_rate": round((financial_summary.successful_amount / financial_summary.total_amount * 100), 2) if financial_summary.total_amount and financial_summary.total_amount > 0 else 0,
            "payment_methods": payment_methods_data
       
        },
        "top_schools": [
            {
                "school_id": school.school_id,
                "school_name": school.school_name,
                "applications_count": school.applications_count
            } for school in top_schools
        ],
        "top_countries": [
            {
                "country_name": country.country_name,
                "students_count": country.students_count
            } for country in top_countries
        ],
        "monthly_trend": [
            {
                "month": month.month.strftime("%Y-%m"),
                "count": month.count
            } for month in monthly_trend
        ],
        "rating_statistics":  get_rating_statistics(db)
    }

def get_information_requests_statistics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques sur les demandes d'information soumises par les étudiants.
    """
        
    # Requête de base pour filtrer les demandes d'information pour cette école
    base_query = db.query(InformationRequestModel).join(
        StudentFiliereModel,
        InformationRequestModel.student_filiere_id == StudentFiliereModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        base_query = base_query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    # Nombre total de demandes
    total_requests = base_query.count()
    
    # Statistiques par statut
    status_stats = db.query(
        InformationRequestModel.status,
        func.count(InformationRequestModel.id).label('count')
    ).join(
        StudentFiliereModel,
        InformationRequestModel.student_filiere_id == StudentFiliereModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        status_stats = status_stats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    status_stats = status_stats.group_by(InformationRequestModel.status).all()
    
    # Formater les résultats par statut
    status_data = {status.value: 0 for status in InformationRequestStatus}
    for status, count in status_stats:
        status_data[status.value] = count
    
    # Statistiques par type
    type_stats = db.query(
        InformationRequestModel.type,
        func.count(InformationRequestModel.id).label('count')
    ).join(
        StudentFiliereModel,
        InformationRequestModel.student_filiere_id == StudentFiliereModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        type_stats = type_stats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    type_stats = type_stats.group_by(InformationRequestModel.type).all()
    
    # Formater les résultats par type
    type_data = {type.value: 0 for type in InformationRequestType}
    for req_type, count in type_stats:
        type_data[req_type.value] = count
    
    # Temps moyen de résolution
    avg_resolution_time = db.query(
        func.avg(
            func.extract('epoch', InformationRequestModel.updated_at - InformationRequestModel.created_at) / 3600
        ).label('avg_hours')
    ).join(
        StudentFiliereModel,
        InformationRequestModel.student_filiere_id == StudentFiliereModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        InformationRequestModel.status.in_([
            InformationRequestStatus.RESPONDED,
            InformationRequestStatus.CLOSED
        ])
    )
    
    if session_id:
        avg_resolution_time = avg_resolution_time.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    avg_resolution_time = avg_resolution_time.scalar()
    
    # Demandes non résolues
    unresolved_requests = db.query(InformationRequestModel).join(
        StudentFiliereModel,
        InformationRequestModel.student_filiere_id == StudentFiliereModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        InformationRequestModel.status.in_([
            InformationRequestStatus.PENDING,
            InformationRequestStatus.NEEDS_MORE_INFO
        ])
    )
    
    if session_id:
        unresolved_requests = unresolved_requests.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    unresolved_requests = unresolved_requests.all()
    
    # Formater les demandes non résolues
    unresolved_details = []
    for request in unresolved_requests:
        student_filiere = db.query(StudentFiliereModel).filter(StudentFiliereModel.id == request.student_filiere_id).first()
        student_name = f"{student_filiere.student.first_name} {student_filiere.student.last_name}" if student_filiere and student_filiere.student else "N/A"
        
        unresolved_details.append({
            "request_id": request.id,
            "student_name": student_name,
            "type": request.type.value,
            "status": request.status.value,
            "request_text": request.request_text,
            "created_at": request.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "days_pending": (datetime.now() - request.created_at).days
        })
    
    # Retourner les statistiques complètes des demandes d'information
    return {
        "total_requests": total_requests,
        "by_status": status_data,
        "by_type": type_data,
        "avg_resolution_time_hours": round(avg_resolution_time, 2) if avg_resolution_time else 0,
        "unresolved_count": len(unresolved_details),
        "unresolved_requests": unresolved_details
    }

def get_interview_statistics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques sur les entretiens d'admission pour l'école.
    """
    # Requête de base pour les entretiens associés à cette école
    base_query = db.query(InterviewModel).join(
        StudentModel,
        InterviewModel.student_id == StudentModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.student_id == StudentModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        base_query = base_query.filter(InterviewModel.session_id == session_id)
    
    # Nombre total d'entretiens
    total_interviews = base_query.count()
    
    # Statistiques par statut
    status_stats = db.query(
        InterviewModel.status,
        func.count(InterviewModel.id).label('count')
    ).join(
        StudentModel,
        InterviewModel.student_id == StudentModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.student_id == StudentModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        status_stats = status_stats.filter(InterviewModel.session_id == session_id)
    
    status_stats = status_stats.group_by(InterviewModel.status).all()
    
    # Formater les résultats par statut
    status_data = {status.value: 0 for status in InterviewStatus}
    for status, count in status_stats:
        status_data[status.value] = count
    
    # Entretiens à venir (planifiés mais pas encore réalisés)
    upcoming_interviews = db.query(InterviewModel).join(
        StudentModel,
        InterviewModel.student_id == StudentModel.id
    ).join(
        StudentFiliereModel,
        StudentFiliereModel.student_id == StudentModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        InterviewModel.status == InterviewStatus.scheduled,
        InterviewModel.scheduled_time > datetime.now()
    )
    
    if session_id:
        upcoming_interviews = upcoming_interviews.filter(InterviewModel.session_id == session_id)
    
    upcoming_interviews = upcoming_interviews.order_by(InterviewModel.scheduled_time).all()
    
    # Formater les entretiens à venir
    upcoming_details = []
    for interview in upcoming_interviews:
        student = db.query(StudentModel).filter(StudentModel.id == interview.student_id).first()
        student_name = f"{student.first_name} {student.last_name}" if student else "N/A"
        
        upcoming_details.append({
            "interview_id": interview.id,
            "student_name": student_name,
            "scheduled_time": interview.scheduled_time.strftime("%Y-%m-%d %H:%M:%S"),
            "days_until": (interview.scheduled_time - datetime.now()).days
        })
    
    # Taux de conversion des entretiens (nombre d'inscriptions après entretien)
    completed_interviews = status_data.get(InterviewStatus.completed.value, 0)
    accepted_students = db.query(func.count(StudentFiliereModel.id)).join(
        StudentModel,
        StudentFiliereModel.student_id == StudentModel.id
    ).join(
        InterviewModel,
        InterviewModel.student_id == StudentModel.id
    ).join(
        FiliereSchoolSiteSessionModel,
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel,
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        InterviewModel.status == InterviewStatus.completed,
        StudentFiliereModel.status == 'accepted'
    )
    
    if session_id:
        accepted_students = accepted_students.filter(InterviewModel.session_id == session_id)
    
    accepted_students = accepted_students.scalar() or 0
    
    interview_conversion_rate = round((accepted_students / completed_interviews * 100), 2) if completed_interviews > 0 else 0
    
    # Retourner les statistiques complètes des entretiens
    return {
        "total_interviews": total_interviews,
        "by_status": status_data,
        "upcoming_count": len(upcoming_details),
        "upcoming_interviews": upcoming_details,
        "completion_rate": round((completed_interviews / total_interviews * 100), 2) if total_interviews > 0 else 0,
        "conversion_stats": {
            "completed_interviews": completed_interviews,
            "accepted_after_interview": accepted_students,
            "conversion_rate": interview_conversion_rate
        }
    }
    
def get_geographic_distribution_statistics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques sur la répartition géographique des étudiants de l'école.
    """

    # Répartition par pays
    country_distribution = db.query(
        CountryModel.id.label('country_id'),
        CountryModel.name.label('country_name'),
        CountryModel.country_iso.label('country_iso'),
        func.count(StudentModel.id).label('student_count')
    ).join(
        StudentModel, StudentModel.country_id == CountryModel.id
    ).join(
        StudentFiliereModel, StudentFiliereModel.student_id == StudentModel.id
    ).join(
        FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.status.in_([ApplicationStatus.accepted, ApplicationStatus.enrolled])
    )

    if session_id:
        country_distribution = country_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    country_distribution = country_distribution.group_by(
        CountryModel.id,
        CountryModel.name,
        CountryModel.country_iso
    ).order_by(
        func.count(StudentModel.id).desc(),
        func.min(CountryModel.country_iso).asc()
    ).all()

    # Répartition par ville pour les 5 principaux pays
    top_countries = [country.country_id for country in country_distribution[:5]]
    cities_by_country = {}

    for country_id in top_countries:
        city_distribution = db.query(
            CityModel.name.label('city_name'),
            func.count(StudentModel.id).label('student_count')
        ).join(
            StudentModel, StudentModel.city_id == CityModel.id
        ).join(
            StudentFiliereModel, StudentFiliereModel.student_id == StudentModel.id
        ).join(
            FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            SchoolSiteModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            SchoolSiteModel.school_id == school_id,
            StudentFiliereModel.status.in_([ApplicationStatus.accepted, ApplicationStatus.enrolled]),
            StudentModel.country_id == country_id
        )

        if session_id:
            city_distribution = city_distribution.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

        city_distribution = city_distribution.group_by(
            CityModel.name
        ).order_by(
            func.count(StudentModel.id).desc()
        ).all()

        cities_by_country[country_id] = [
            {"city_name": city.city_name, "student_count": city.student_count}
            for city in city_distribution
        ]

    # Identifier le pays local de l'école
    local_country_row = db.query(SchoolSiteModel.country_id).filter(
        SchoolSiteModel.school_id == school_id
    ).first()
    local_country_id = local_country_row[0] if local_country_row else None

    # Répartition local vs international
    origin_expr = case(
        (StudentModel.country_id == local_country_id, "local"),
        else_="international"
    ).label("origin")

    local_vs_international = db.query(
        origin_expr,
        func.count(StudentModel.id).label("student_count")
    ).select_from(CountryModel).join(
        StudentModel, StudentModel.country_id == CountryModel.id
    ).join(
        StudentFiliereModel, StudentFiliereModel.student_id == StudentModel.id
    ).join(
        FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).join(
        SchoolSiteModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )

    if session_id:
        local_vs_international = local_vs_international.filter(FiliereSchoolSiteSessionModel.session_id == session_id)

    local_vs_international = local_vs_international.group_by(origin_expr).all()

    # Préparer les données local vs international
    local_international_data = {"local": 0, "international": 0}
    for origin, count in local_vs_international:
        local_international_data[origin] = count

    total = local_international_data["local"] + local_international_data["international"]
    international_percentage = round((local_international_data["international"] / total) * 100, 2) if total > 0 else 0

    # Retourner les statistiques
    return {
        "countries": [
            {
                "country_id": country.country_id,
                "country_name": country.country_name,
                "country_iso": country.country_iso,
                "student_count": country.student_count
            } for country in country_distribution
        ],
        "top_cities_by_country": {
            str(country_id): cities for country_id, cities in cities_by_country.items()
        },
        "local_vs_international": local_international_data,
        "international_percentage": international_percentage
    }

def get_satisfaction_statistics(db: Session, school_id: int):
    """
    Analyse les statistiques des évaluations données à une école spécifique.
    
    Cette fonction collecte et analyse les données d'évaluation pour une école donnée afin de fournir:
    - La note moyenne globale pour l'école
    - Les 5 meilleurs sites d'école selon les évaluations
    - La distribution des notes
    - L'évolution des évaluations au fil du temps
    - Les commentaires récents les plus pertinents
    
    Args:
        db (Session): Session de base de données
        school_id (int): Identifiant de l'école à analyser
        
    Returns:
        dict: Statistiques détaillées sur les évaluations de l'école
    """
    print(f"school_id: ===============> {school_id}")
    
    # Filtre commun pour les évaluations actives de cette école
    active_ratings_filter = [
        RatingModel.is_active == True,
        SchoolSiteModel.school_id == school_id
    ]
    
    # 1. Note moyenne globale avec count total des évaluations
    avg_rating_query = db.query(
        func.avg(RatingModel.rating).label('avg_rating'),
        func.count(RatingModel.id).label('total_ratings')
    ).join(
        SchoolSiteModel,
        RatingModel.school_site_id == SchoolSiteModel.id
    ).filter(
        *active_ratings_filter
    )
    
    avg_rating_result = avg_rating_query.first()
    avg_rating = round(avg_rating_result.avg_rating or 0, 2)
    total_ratings = avg_rating_result.total_ratings
    
    # 2. Meilleurs sites d'école par note avec plus de détails
    top_sites = db.query(
        SchoolSiteModel.id.label('site_id'),
        SchoolSiteModel.name.label('site_name'),
        func.avg(RatingModel.rating).label('avg_rating'),
        func.count(RatingModel.id).label('ratings_count'),
        # Ajouter distribution par étoile pour chaque site
        func.sum(case((RatingModel.rating == 5, 1), else_=0)).label('five_stars'),
        func.sum(case((RatingModel.rating == 4, 1), else_=0)).label('four_stars'),
        func.sum(case((RatingModel.rating == 3, 1), else_=0)).label('three_stars'),
        func.sum(case((RatingModel.rating == 2, 1), else_=0)).label('two_stars'),
        func.sum(case((RatingModel.rating == 1, 1), else_=0)).label('one_star')
    ).join(
        RatingModel,
        RatingModel.school_site_id == SchoolSiteModel.id
    ).filter(
        *active_ratings_filter
    ).group_by(
        SchoolSiteModel.id,
        SchoolSiteModel.name
    ).having(
        func.count(RatingModel.id) >= 1  # Au moins 1 évaluation (paramètre ajustable)
    ).order_by(
        desc(func.avg(RatingModel.rating)),
        desc(func.count(RatingModel.id))  # En cas d'égalité, prioriser ceux avec plus d'avis
    ).limit(5).all()
    
    # 3. Distribution des notes (améliorée pour assurer toutes les valeurs de 1 à 5)
    rating_distribution = {}
    for i in range(1, 6):
        count = db.query(func.count(RatingModel.id)).join(
            SchoolSiteModel,
            RatingModel.school_site_id == SchoolSiteModel.id
        ).filter(
            *active_ratings_filter,
            func.round(RatingModel.rating) == i
        ).scalar() or 0
        rating_distribution[str(i)] = count
    
    # 4. Évolution des évaluations au fil du temps (6 derniers mois)
    today = datetime.now()
    six_months_ago = today - timedelta(days=180)
    
    monthly_ratings = db.query(
        extract('year', RatingModel.created_at).label('year'),
        extract('month', RatingModel.created_at).label('month'),
        func.count(RatingModel.id).label('count'),
        func.avg(RatingModel.rating).label('avg_rating')
    ).join(
        SchoolSiteModel,
        RatingModel.school_site_id == SchoolSiteModel.id
    ).filter(
        *active_ratings_filter,
        RatingModel.created_at >= six_months_ago
    ).group_by(
        extract('year', RatingModel.created_at),
        extract('month', RatingModel.created_at)
    ).order_by(
        extract('year', RatingModel.created_at),
        extract('month', RatingModel.created_at)
    ).all()
    
    # Dictionnaire des noms de mois en français
    month_names = {
        1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
        5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 
        9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
    }
    
    trend_data = []
    for item in monthly_ratings:
        month_name = f"{month_names[int(item.month)]} {int(item.year)}"
        trend_data.append({
            "month": month_name,
            "count": item.count,
            "avg_rating": round(item.avg_rating, 2)
        })
    
    # 5. Commentaires récents les plus pertinents (avec au moins 3 étoiles)
    recent_comments = db.query(
        RatingModel.id,
        RatingModel.rating,
        RatingModel.comment,
        RatingModel.created_at,
        StudentModel.first_name,
        StudentModel.last_name,
        SchoolSiteModel.name.label('school_site_name')
    ).join(
        StudentModel,
        StudentModel.id == RatingModel.student_id
    ).join(
        SchoolSiteModel,
        SchoolSiteModel.id == RatingModel.school_site_id
    ).filter(
        *active_ratings_filter,
        RatingModel.comment.isnot(None),
        RatingModel.comment != '',
        RatingModel.rating >= 3
    ).order_by(
        desc(RatingModel.created_at)
    ).limit(5).all()
    
    # Formater les résultats
    top_site_list = [
        {
            "site_id": site.site_id,
            "site_name": site.site_name,
            "avg_rating": round(site.avg_rating, 2),
            "ratings_count": site.ratings_count,
            "rating_distribution": {
                "5": site.five_stars,
                "4": site.four_stars,
                "3": site.three_stars,
                "2": site.two_stars,
                "1": site.one_star
            }
        } for site in top_sites
    ]
    
    comments_list = [
        {
            "id": comment.id,
            "rating": comment.rating,
            "comment": comment.comment,
            "student_name": f"{comment.first_name} {comment.last_name[0]}.",  # Anonymisation partielle
            "school_site": comment.school_site_name,
            "date": comment.created_at.strftime("%d/%m/%Y")
        } for comment in recent_comments
    ]
    
    # 6. Récupérer les informations générales de l'école
    school_info = db.query(
        SchoolModel.name,
        SchoolModel.type,
        SchoolModel.year_founded,
        func.count(SchoolSiteModel.id).label('sites_count')
    ).outerjoin(
        SchoolSiteModel,
        SchoolSiteModel.school_id == SchoolModel.id
    ).filter(
        SchoolModel.id == school_id
    ).group_by(
        SchoolModel.id,
        SchoolModel.name,
        SchoolModel.type,
        SchoolModel.year_founded
    ).first()
    
    # Rassembler toutes les statistiques
    satisfaction_stats = {
        "school_id": school_id,
        "school_name": school_info.name if school_info else "Inconnu",
        "school_type": school_info.type.value if school_info and school_info.type else None,
        "year_founded": school_info.year_founded if school_info else None,
        "sites_count": school_info.sites_count if school_info else 0,
        "avg_rating": avg_rating,
        "total_ratings": total_ratings,
        "top_sites": top_site_list,
        "distribution": rating_distribution,
        "trend": trend_data,
        "recent_comments": comments_list
    }
    
    return satisfaction_stats

def get_certificate_statistics(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Fournit des statistiques sur les certificats délivrés aux étudiants de l'école.
    """
    
    # Base de requête pour filtrer par école
    base_query = db.query(StudentCertificateModel).join(
        StudentSessionModel,
        StudentCertificateModel.student_session_id == StudentSessionModel.id
    ).join(
        SchoolSiteModel,
        StudentSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        base_query = base_query.filter(StudentSessionModel.session_id == session_id)
    
    # Nombre total de certificats délivrés
    total_certificates = base_query.count()
    
    # Certificats par type
    certificates_by_type = db.query(
        CertificateModel.id.label('certificate_id'),
        CertificateModel.title.label('certificate_title'),
        func.count(StudentCertificateModel.id).label('count')
    ).join(
        StudentCertificateModel,
        StudentCertificateModel.certificate_id == CertificateModel.id
    ).join(
        StudentSessionModel,
        StudentCertificateModel.student_session_id == StudentSessionModel.id
    ).join(
        SchoolSiteModel,
        StudentSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        certificates_by_type = certificates_by_type.filter(StudentSessionModel.session_id == session_id)
    
    certificates_by_type = certificates_by_type.group_by(
        CertificateModel.id,
        CertificateModel.title
    ).order_by(
        func.count(StudentCertificateModel.id).desc()
    ).all()
    
    # Certificats par filière
    certificates_by_program = db.query(
        FiliereModel.id.label('filiere_id'),
        FiliereModel.name.label('filiere_name'),
        func.count(StudentCertificateModel.id).label('count')
    ).join(
        StudentSessionModel,
        StudentSessionModel.filiere_id == FiliereModel.id
    ).join(
        StudentCertificateModel,
        StudentCertificateModel.student_session_id == StudentSessionModel.id
    ).join(
        SchoolSiteModel,
        StudentSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        certificates_by_program = certificates_by_program.filter(StudentSessionModel.session_id == session_id)
    
    certificates_by_program = certificates_by_program.group_by(
        FiliereModel.id,
        FiliereModel.name
    ).order_by(
        func.count(StudentCertificateModel.id).desc()
    ).all()
    
    # Certificats par site
    certificates_by_site = db.query(
        SchoolSiteModel.id.label('site_id'),
        SchoolSiteModel.name.label('site_name'),
        func.count(StudentCertificateModel.id).label('count')
    ).join(
        StudentSessionModel,
        StudentSessionModel.school_site_id == SchoolSiteModel.id
    ).join(
        StudentCertificateModel,
        StudentCertificateModel.student_session_id == StudentSessionModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        certificates_by_site = certificates_by_site.filter(StudentSessionModel.session_id == session_id)
    
    certificates_by_site = certificates_by_site.group_by(
        SchoolSiteModel.id,
        SchoolSiteModel.name
    ).order_by(
        func.count(StudentCertificateModel.id).desc()
    ).all()
    
    # Tendance temporelle des certificats délivrés
    certificates_trend = db.query(
        func.date_trunc('month', StudentCertificateModel.issue_date).label('month'),
        func.count(StudentCertificateModel.id).label('count')
    ).join(
        StudentSessionModel,
        StudentCertificateModel.student_session_id == StudentSessionModel.id
    ).join(
        SchoolSiteModel,
        StudentSessionModel.school_site_id == SchoolSiteModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        certificates_trend = certificates_trend.filter(StudentSessionModel.session_id == session_id)
    
    certificates_trend = certificates_trend.group_by(
        func.date_trunc('month', StudentCertificateModel.issue_date)
    ).order_by(
        func.date_trunc('month', StudentCertificateModel.issue_date)
    ).all()
    
    # Retourner les statistiques des certificats
    return {
        "total_certificates": total_certificates,
        "by_type": [
            {
                "certificate_id": cert.certificate_id,
                "certificate_title": cert.certificate_title,
                "count": cert.count
            } for cert in certificates_by_type
        ],
        "by_program": [
            {
                "program_id": prog.filiere_id,
                "program_name": prog.filiere_name,
                "count": prog.count
            } for prog in certificates_by_program
        ],
        "by_site": [
            {
                "site_id": site.site_id,
                "site_name": site.site_name,
                "count": site.count
            } for site in certificates_by_site
        ],
        "monthly_trend": [
            {
                "month": month.month.strftime("%Y-%m"),
                "count": month.count
            } for month in certificates_trend
        ]
    }

def get_comprehensive_school_dashboard(db: Session, admin_id: int, session_id: Optional[int] = None):
    """
    Fournit un tableau de bord complet pour l'administrateur d'une école, combinant toutes les statistiques.
    
    Args:
        db (Session): Session de base de données
        admin_id (int): ID de l'administrateur de l'école
        session_id (Optional[int]): ID de la session (si filtrage par session)
    
    Returns:
        dict: Statistiques complètes pour le tableau de bord administrateur
    """
    # Récupérer l'école associée à l'administrateur
    
    admin = db.query(UserModel).filter(UserModel.id == admin_id).first()
    if not admin or not admin.school_id:
        raise HTTPException(status_code=404, detail="Administrateur d'école non trouvé ou non associé à une école")
    
    school_id = admin.school_id
    
    # Récupérer toutes les statistiques
    school_overview = get_school_overview(db, school_id, session_id)
    school_sites_stats = get_school_sites_statistics(db, school_id, session_id)
    registration_stats = get_school_registration_statistics(db, school_id, session_id)
    financial_stats = get_school_financial_statistics(db, school_id, session_id)
    student_demographics = get_school_student_demographics(db, school_id, session_id)
    program_performance = get_school_program_performance(db, school_id, session_id)
    conversion_funnel = get_school_conversion_funnel(db, school_id, session_id)
    document_validation = get_school_document_validation_stats(db, school_id, session_id)
    information_requests = get_information_requests_statistics(db, school_id, session_id)
    interview_stats = get_interview_statistics(db, school_id, session_id)
    geographic_stats = get_geographic_distribution_statistics(db, school_id, session_id)
    satisfaction_stats = get_satisfaction_statistics(db, school_id)
    certificate_stats = get_certificate_statistics(db, school_id, session_id)
    conversion_rates = get_school_application_conversion_rates(db, school_id, session_id)
    
    # Compiler toutes les statistiques dans un tableau de bord complet
    dashboard = {
        "school_overview": school_overview,
        "school_sites": school_sites_stats,
        "registrations": registration_stats,
        "finances": financial_stats,
        "students": student_demographics,
        "programs": program_performance,
        "conversion_funnel": conversion_funnel,
        "documents": document_validation,
        "information_requests": information_requests,
        "interviews": interview_stats,
        "geographic_distribution": geographic_stats,
        "satisfaction": satisfaction_stats,
        "certificates": certificate_stats,
        "conversion_rates": conversion_rates
    }
    
    # Ajout d'indicateurs clés de performance (KPI) pour un aperçu rapide
    kpis = {
        "total_applications": registration_stats["total_registrations"],
        "enrolled_students": registration_stats["registrations_by_status"].get("enrolled", 0),
        "conversion_rate": conversion_funnel["conversion_rates"]["overall"]["rate"],
        "total_revenue": financial_stats["summary"]["successful_amount"],
        "avg_student_rating": satisfaction_stats["avg_rating"],
        "international_students_percentage": geographic_stats["international_percentage"],
        "pending_documents": document_validation["global_stats"]["pending_documents"],
        "unresolved_requests": information_requests["unresolved_count"],
        "upcoming_interviews": interview_stats["upcoming_count"]
    }
    
    dashboard["kpis"] = kpis
    
    return dashboard


try:
    locale.setlocale(locale.LC_TIME, 'fr_FR.UTF-8')  # Pour Linux
except locale.Error:
    try:
        locale.setlocale(locale.LC_TIME, 'fr_FR')  # Pour Windows ou fallback
    except locale.Error:
        pass  # On continue avec la locale par défaut si indisponible

# @cache_json_with_params(
#     namespace="stats", 
#     prefix="yearly_breakup", 
#     expire=60 * 30, 
#     ignore_params=["db"]
# )
def get_yearly_breakup_statistics(
    db: Session, 
    year: Optional[int] = None,
    lang: Optional[str] = "fr_FR"  # Langue par défaut, peut être changée selon les besoins
):
    try:
        if not year:
            year = datetime.now().year

        # Configurer la locale pour la langue souhaitée
        try:
            locale.setlocale(locale.LC_TIME, lang)
        except locale.Error:
            # Fallback en cas d'échec
            locale.setlocale(locale.LC_TIME, '')

        current_year_revenue = db.query(func.sum(PaymentModel.amount))\
            .filter(func.extract('year', PaymentModel.date) == year)\
            .scalar() or 0

        previous_year_revenue = db.query(func.sum(PaymentModel.amount))\
            .filter(func.extract('year', PaymentModel.date) == year - 1)\
            .scalar() or 0

        other_years_revenue = db.query(func.sum(PaymentModel.amount))\
            .filter(func.extract('year', PaymentModel.date) < year - 1)\
            .scalar() or 0

        total_revenue_all_years = current_year_revenue + previous_year_revenue + other_years_revenue

        growth_percentage = 0
        if previous_year_revenue > 0:
            growth_percentage = round(
                ((current_year_revenue - previous_year_revenue) / previous_year_revenue) * 100
            )

        # Générer les données mensuelles avec noms de mois correctement localisés
        series = []
        month_names = {
            1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
            5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 
            9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
        }
        
        # Vous pouvez également utiliser une approche plus dynamique basée sur la locale:
        # month_names = {i: calendar.month_name[i].capitalize() for i in range(1, 13)}
        
        for month in range(1, 13):
            amount = db.query(func.sum(PaymentModel.amount))\
                .filter(func.extract('year', PaymentModel.date) == year)\
                .filter(func.extract('month', PaymentModel.date) == month)\
                .scalar() or 0

            # Utiliser le nom du mois à partir du dictionnaire
            month_name = month_names[month]
            series.append({"name": month_name, "value": int(amount)})

        return {
            "totalRevenue": int(current_year_revenue),
            "growthPercentage": growth_percentage,
            "series": series
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# @cache_json_with_params(
#     namespace="stats", 
#     prefix="monthly_earnings", 
#     expire=60*30, 
#     ignore_params=["db"]
# )
def get_monthly_earnings_statistics(
    db: Session, 
    year: Optional[int] = None, 
    month: Optional[int] = None
):
    try:       
        # Use current year and month if not specified
        if not year or not month:
            now = datetime.now()
            year = year or now.year
            month = month or now.month
        
        # Get monthly earnings for current month
        current_month_earnings = db.query(func.sum(PaymentModel.amount))\
                                .filter(
                                    func.extract('year', PaymentModel.date) == year,
                                    func.extract('month', PaymentModel.date) == month
                                )\
                                .scalar() or 0
        
        # Get monthly earnings for previous month
        previous_month = month - 1 if month > 1 else 12
        previous_month_year = year if month > 1 else year - 1
        
        previous_month_earnings = db.query(func.sum(PaymentModel.amount))\
                                 .filter(
                                     func.extract('year', PaymentModel.date) == previous_month_year,
                                     func.extract('month', PaymentModel.date) == previous_month
                                 )\
                                 .scalar() or 0
        
        # Calculate growth percentage
        growth_percentage = 0
        if previous_month_earnings > 0:
            growth_percentage = round(((current_month_earnings - previous_month_earnings) / previous_month_earnings) * 100)
        
        # Dictionnaire des noms de mois en français
        month_names = {
            1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
            5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 
            9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
        }
        
        # Get monthly data for the last 7 months
        monthly_data = []
        
        # Calculer à partir du mois actuel en remontant dans le temps
        current_date = datetime(year, month, 1)
        
        for i in range(7):
            # Calculer la date cible en soustrayant i mois de la date actuelle
            target_date = current_date - relativedelta(months=i)
            target_month = target_date.month
            target_year = target_date.year
            
            month_earnings = db.query(func.sum(PaymentModel.amount))\
                            .filter(
                                func.extract('year', PaymentModel.date) == target_year,
                                func.extract('month', PaymentModel.date) == target_month
                            )\
                            .scalar() or 0
            
            month_earnings_value = int(month_earnings / 1000)
            
            # Formater le nom du mois comme "Mois Année" (ex: "Janvier 2023")
            month_name = f"{month_names[target_month]} {target_year}"
            
            # Insérer au début pour conserver l'ordre chronologique
            monthly_data.insert(0, {"name": month_name, "value": month_earnings_value})
        
        # Format series as name-value pairs for charting
        series = monthly_data
        return {
            "monthlyEarnings": int(current_month_earnings),
            "growthPercentage": growth_percentage,
            "series": series
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# @cache_json(
#     namespace="stats", 
#     prefix="profit_by_country", 
#     expire=60 * 30
# )
def get_profit_by_country_statistics(
    db: Session
):
    try:
        now = datetime.now()
        six_months_ago = now - timedelta(days=180)

        # Top countries by payment amount (no duplicate join on StudentModel)
        top_countries = db.query(
            CountryModel.name,
            func.sum(PaymentModel.amount).label('total_amount')
        ).join(
            SchoolSiteModel, SchoolSiteModel.country_id == CountryModel.id
        ).join(
            FiliereSchoolSiteSessionModel, FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).join(
            StudentFiliereModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            StudentModel, StudentFiliereModel.student_id == StudentModel.id
        ).join(
            PaymentModel, PaymentModel.student_id == StudentModel.id
        ).group_by(
            CountryModel.name
        ).order_by(
            func.sum(PaymentModel.amount).desc()
        ).limit(5).all()

        # Monthly profit for the last 6 months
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

            month_profit = db.query(func.sum(PaymentModel.amount)).filter(
                func.extract('year', PaymentModel.date) == target_year,
                func.extract('month', PaymentModel.date) == target_month
            ).scalar() or 0

            month_profit_value = int(month_profit / 1000)  # Scale down for display
            monthly_profit.insert(0, {"name": month_name, "value": month_profit_value})

        return {
            "countries": [{"name": country, "amount": int(amount)} for country, amount in top_countries],
            "series": monthly_profit,
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_school_application_conversion_rates(db: Session, school_id: int, session_id: Optional[int] = None):
    """
    Calcule les taux de conversion entre les différentes étapes du processus d'inscription pour une école spécifique.
    
    Cette fonction analyse les demandes d'inscription et calcule les taux de conversion
    à chaque étape du processus (validation, acceptation, inscription) pour une école donnée.
    Possibilité de filtrer par session académique.
    
    Args:
        db (Session): Session de base de données
        school_id (int): Identifiant de l'école à analyser
        session_id (Optional[int]): Identifiant de la session académique (optionnel)
        
    Returns:
        dict: Statistiques des taux de conversion pour l'école avec détails par site et par programme
    """
    from sqlalchemy import func, desc
    
    # Construire les filtres de base
    filters = []
    joins = []
    
    # Toujours joindre FiliereSchoolSiteSession pour accéder aux sites d'école
    joins.append((FiliereSchoolSiteSessionModel, FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id))
    
    # Joindre SchoolSite pour filtrer par école
    joins.append((SchoolSiteModel, SchoolSiteModel.id == FiliereSchoolSiteSessionModel.school_site_id))
    
    # Filtre pour l'école spécifique
    filters.append(SchoolSiteModel.school_id == school_id)
    
    # Filtrer par session si spécifié
    if session_id:
        filters.append(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    # Construire la requête de base
    base_query = db.query(StudentFiliereModel)
    
    # Appliquer toutes les jointures
    for join_model, join_condition in joins:
        base_query = base_query.join(join_model, join_condition)
    
    # Appliquer tous les filtres
    for filter_condition in filters:
        base_query = base_query.filter(filter_condition)
    
    # 1. Obtenir les statistiques globales pour l'école
    total_applications = base_query.count()
    validated_applications = base_query.filter(StudentFiliereModel.status == ApplicationStatus.validated).count()
    accepted_applications = base_query.filter(StudentFiliereModel.status == ApplicationStatus.accepted).count()
    enrolled_students = base_query.filter(StudentFiliereModel.status == ApplicationStatus.enrolled).count()
    rejected_applications = base_query.filter(StudentFiliereModel.status == ApplicationStatus.rejected).count()
    final_choice_applications = base_query.filter(StudentFiliereModel.status == ApplicationStatus.final_choice).count()
    
    # Obtenir les noms de l'école et de la session
    school_name = db.query(SchoolModel.name).filter(SchoolModel.id == school_id).scalar() or "Inconnu"
    session_name = None
    if session_id:
        session_name = db.query(SessionModel.name).filter(SessionModel.id == session_id).scalar() or "Inconnu"
    
    # 2. Obtenir les statistiques par site d'école
    site_stats = db.query(
        SchoolSiteModel.id.label('site_id'),
        SchoolSiteModel.name.label('site_name'),
        func.count(StudentFiliereModel.id).label('total_applications'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.validated, 1), else_=0)).label('validated'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.accepted, 1), else_=0)).label('accepted'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.enrolled, 1), else_=0)).label('enrolled'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.rejected, 1), else_=0)).label('rejected'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.final_choice, 1), else_=0)).label('final_choice')
    ).join(
        FiliereSchoolSiteSessionModel, 
        FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
    ).join(
        StudentFiliereModel, 
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        site_stats = site_stats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    site_stats = site_stats.group_by(
        SchoolSiteModel.id,
        SchoolSiteModel.name
    ).order_by(
        desc(func.count(StudentFiliereModel.id))
    ).all()
    
    # 3. Obtenir les statistiques par programme (filière)
    program_stats = db.query(
        FiliereModel.id.label('filiere_id'),
        FiliereModel.name.label('filiere_name'),
        FiliereModel.code.label('filiere_code'),
        func.count(StudentFiliereModel.id).label('total_applications'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.validated, 1), else_=0)).label('validated'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.accepted, 1), else_=0)).label('accepted'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.enrolled, 1), else_=0)).label('enrolled'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.rejected, 1), else_=0)).label('rejected'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.final_choice, 1), else_=0)).label('final_choice')
    ).join(
        FiliereSchoolSiteSessionModel, 
        FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id
    ).join(
        SchoolSiteModel, 
        SchoolSiteModel.id == FiliereSchoolSiteSessionModel.school_site_id
    ).join(
        StudentFiliereModel, 
        StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
    ).filter(
        SchoolSiteModel.school_id == school_id
    )
    
    if session_id:
        program_stats = program_stats.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    program_stats = program_stats.group_by(
        FiliereModel.id,
        FiliereModel.name,
        FiliereModel.code
    ).order_by(
        desc(func.count(StudentFiliereModel.id))
    ).all()
    
    # 4. Obtenir l'évolution mensuelle des candidatures pour les 12 derniers mois
    from datetime import datetime, timedelta
    twelve_months_ago = datetime.now() - timedelta(days=365)
    
    monthly_applications = db.query(
        extract('year', StudentFiliereModel.created_at).label('year'),
        extract('month', StudentFiliereModel.created_at).label('month'),
        func.count(StudentFiliereModel.id).label('count'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.validated, 1), else_=0)).label('validated'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.accepted, 1), else_=0)).label('accepted'),
        func.sum(case((StudentFiliereModel.status == ApplicationStatus.enrolled, 1), else_=0)).label('enrolled')
    ).join(
        FiliereSchoolSiteSessionModel, 
        FiliereSchoolSiteSessionModel.id == StudentFiliereModel.filiere_school_site_session_id
    ).join(
        SchoolSiteModel, 
        SchoolSiteModel.id == FiliereSchoolSiteSessionModel.school_site_id
    ).filter(
        SchoolSiteModel.school_id == school_id,
        StudentFiliereModel.created_at >= twelve_months_ago
    )
    
    if session_id:
        monthly_applications = monthly_applications.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
    
    monthly_applications = monthly_applications.group_by(
        extract('year', StudentFiliereModel.created_at),
        extract('month', StudentFiliereModel.created_at)
    ).order_by(
        extract('year', StudentFiliereModel.created_at),
        extract('month', StudentFiliereModel.created_at)
    ).all()
    
    # Noms des mois en français
    month_names = {
        1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 
        5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 
        9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
    }
    
    trend_data = []
    for item in monthly_applications:
        month_name = f"{month_names[int(item.month)]} {int(item.year)}"
        trend_data.append({
            "month": month_name,
            "total": item.count,
            "validated": item.validated,
            "accepted": item.accepted,
            "enrolled": item.enrolled
        })
    
    # Calculer les taux de conversion et formater les résultats
    # Taux globaux
    global_rates = {
        "validation_rate": {
            "rate": round((validated_applications / total_applications * 100), 2) if total_applications > 0 else 0,
            "total": validated_applications,
            "base": total_applications
        },
        "acceptance_rate": {
            "rate": round((accepted_applications / validated_applications * 100), 2) if validated_applications > 0 else 0,
            "total": accepted_applications,
            "base": validated_applications
        },
        "enrollment_rate": {
            "rate": round((enrolled_students / accepted_applications * 100), 2) if accepted_applications > 0 else 0,
            "total": enrolled_students,
            "base": accepted_applications
        },
        "overall_conversion": {
            "rate": round((enrolled_students / total_applications * 100), 2) if total_applications > 0 else 0,
            "total": enrolled_students,
            "base": total_applications
        },
        "rejection_rate": {
            "rate": round((rejected_applications / total_applications * 100), 2) if total_applications > 0 else 0,
            "total": rejected_applications,
            "base": total_applications
        },
        "final_choice_rate": {
            "rate": round((final_choice_applications / validated_applications * 100), 2) if validated_applications > 0 else 0,
            "total": final_choice_applications,
            "base": validated_applications
        },
        "total_applications": total_applications
    }
    
    # Formater les statistiques par site
    site_data = []
    for site in site_stats:
        site_total = site.total_applications
        site_validated = site.validated
        site_accepted = site.accepted
        site_enrolled = site.enrolled
        
        site_data.append({
            "site_id": site.site_id,
            "site_name": site.site_name,
            "total_applications": site_total,
            "stats": {
                "validated": site.validated,
                "accepted": site.accepted,
                "enrolled": site.enrolled,
                "rejected": site.rejected,
                "final_choice": site.final_choice
            },
            "rates": {
                "validation_rate": round((site_validated / site_total * 100), 2) if site_total > 0 else 0,
                "acceptance_rate": round((site_accepted / site_validated * 100), 2) if site_validated > 0 else 0,
                "enrollment_rate": round((site_enrolled / site_accepted * 100), 2) if site_accepted > 0 else 0,
                "overall_conversion": round((site_enrolled / site_total * 100), 2) if site_total > 0 else 0
            }
        })
    
    # Formater les statistiques par programme
    program_data = []
    for program in program_stats:
        program_total = program.total_applications
        program_validated = program.validated
        program_accepted = program.accepted
        program_enrolled = program.enrolled
        
        program_data.append({
            "filiere_id": program.filiere_id,
            "filiere_name": program.filiere_name,
            "filiere_code": program.filiere_code,
            "total_applications": program_total,
            "stats": {
                "validated": program.validated,
                "accepted": program.accepted,
                "enrolled": program.enrolled,
                "rejected": program.rejected,
                "final_choice": program.final_choice
            },
            "rates": {
                "validation_rate": round((program_validated / program_total * 100), 2) if program_total > 0 else 0,
                "acceptance_rate": round((program_accepted / program_validated * 100), 2) if program_validated > 0 else 0,
                "enrollment_rate": round((program_enrolled / program_accepted * 100), 2) if program_accepted > 0 else 0,
                "overall_conversion": round((program_enrolled / program_total * 100), 2) if program_total > 0 else 0
            }
        })
    
    # Rassembler toutes les statistiques
    conversion_stats = {
        "school_id": school_id,
        "school_name": school_name,
        "session_id": session_id,
        "session_name": session_name,
        "global_rates": global_rates,
        "site_stats": site_data,
        "program_stats": program_data,
        "monthly_trend": trend_data
    }
    
    return conversion_stats