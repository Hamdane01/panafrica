from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import statistic_service
from app.utils.auth import get_current_user, get_current_student
from app.utils.database import get_db
from app.schemas.v1 import statistic as stats_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import student as student_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/statistics")

# TLS Admin endpoints
@router.get(
    "/admin-dashboard",
    response_model=stats_schemas.AdministrativeDashboard,
    summary="Get complete administrative dashboard statistics"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_admin_dashboard(
    session_id: Optional[int] = Query(None, description="Filter by session ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les statistiques complètes du tableau de bord administratif.

    Cette endpoint fournit une vue complète des statistiques système incluant :
    - Statistiques générales (écoles, étudiants, candidatures)
    - Distribution des statuts de candidature
    - Résumé financier
    - Meilleures écoles
    - Pays avec le plus d'étudiants
    - Tendances mensuelles des candidatures

    Args:
        session_id (Optional[int]): ID de session académique pour filtrer (optionnel).
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Utilisateur authentifié.

    Returns:
        stats_schemas.AdministrativeDashboard: Schéma contenant toutes les statistiques administratives.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return statistic_service.get_administrative_dashboard(db, session_id=session_id, current_user=current_user)

@router.get(
    "/registration-statistics",
    response_model=stats_schemas.RegistrationStatistics,
    summary="Get registration statistics"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_registration_statistics(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les statistiques d'inscription des étudiants par statut.
    
    Cette fonction fournit un décompte des inscriptions d'étudiants catégorisées par leur statut actuel.
    Permet aux administrateurs de suivre l'évolution des candidatures dans le système.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        stats_schemas.RegistrationStatistics: Objet contenant les statistiques avec :
            - pending: Nombre d'inscriptions en attente
            - validated: Nombre d'inscriptions validées
            - rejected: Nombre d'inscriptions rejetées
            - accepted: Nombre d'inscriptions acceptées
            - waitlisted: Nombre d'inscriptions en liste d'attente
            - total: Nombre total d'inscriptions
            - finalized: Nombre d'inscriptions finalisées (étudiants inscrits)
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_registration_statistics(db, current_user=current_user)

@router.get(
    "/distribution-by-country",
    response_model=list[stats_schemas.CountryDistributionadmin],
    summary="Get student distribution by country"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_student_distribution_by_country(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la distribution des étudiants par pays.

    Retourne une liste de pays avec le nombre d'étudiants de chaque pays,
    triée par ordre décroissant de nombre d'étudiants.

    Args:
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Utilisateur authentifié.

    Returns:
        list[stats_schemas.CountryDistributionadmin]: Liste des distributions par pays.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return statistic_service.get_student_distribution_by_country_overall(db)

@router.get(
    "/distribution-by-program",
    response_model=list[stats_schemas.ProgramDistribution],
    summary="Get student distribution by program"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_distribution_by_program(
    session_id: Optional[int] = Query(None, description="Filter by session ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la distribution des étudiants par programme académique.
    
    Cette fonction fournit une analyse de la répartition des étudiants entre les différents
    programmes proposés par l'institution, avec possibilité de filtrer par session académique.
    
    Args:
        session_id (Optional[int]): ID de la session académique pour filtrer (optionnel).
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        list[stats_schemas.ProgramDistribution]: Liste des programmes avec :
            - program_id: Identifiant du programme
            - program_name: Nom du programme
            - student_count: Nombre d'étudiants inscrits
            - percentage: Pourcentage du total
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_distribution_by_program(db, session_id=session_id, current_user=current_user)

@router.get(
    "/registration-trends/{period}",
    response_model=list[stats_schemas.RegistrationTrend],
    summary="Get registration trends by period"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_registration_trends(
    period: stats_schemas.PeriodEnum,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les tendances d'inscription sur une période donnée.

    Retourne les comptes d'inscription agrégés par la période spécifiée.

    Args:
        period (stats_schemas.PeriodEnum): Période d'agrégation (jour, semaine, mois).
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Utilisateur authentifié.

    Returns:
        list[stats_schemas.RegistrationTrend]: Liste des tendances d'inscription.

    Raises:
        HTTPException:
            - 400 si la période est invalide
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return statistic_service.get_registration_trends(db, period=period.value)

@router.get(
    "/conversion-rates",
    response_model=stats_schemas.ConversionRates,
    summary="Get application conversion rates"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_conversion_rates(
    session_id: Optional[int] = Query(None, description="Filter by session ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les taux de conversion entre les différentes étapes du processus d'inscription.
    
    Cette fonction calcule et retourne les taux de passage entre les principales étapes
    du parcours d'inscription des étudiants (validation, acceptation, inscription finale).
    
    Args:
        session_id (Optional[int]): ID de la session académique pour filtrer (optionnel).
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        stats_schemas.ConversionRates: Objet contenant les taux de conversion avec :
            - validation_rate: Taux de passage de 'pending' à 'validated'
            - acceptance_rate: Taux de passage de 'validated' à 'accepted'
            - enrollment_rate: Taux de passage de 'accepted' à 'enrolled'
            - overall_conversion: Taux global de 'pending' à 'enrolled'
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_application_conversion_rates(db, session_id=session_id, current_user=current_user)

@router.get(
    "/school-performance",
    response_model=list[stats_schemas.SchoolPerformanceMetric],
    summary="Get school performance metrics"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_school_performance(
    session_id: Optional[int] = Query(None, description="Filter by session ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les indicateurs de performance pour toutes les écoles.
    
    Cette fonction fournit des métriques comparatives sur les performances des écoles
    en termes de nombre de candidatures, taux d'acceptation et d'inscription.
    
    Args:
        session_id (Optional[int]): ID de la session académique pour filtrer (optionnel).
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        list[stats_schemas.SchoolPerformanceMetric]: Liste des écoles avec :
            - school_id: Identifiant de l'école
            - school_name: Nom de l'école
            - application_count: Nombre total de candidatures
            - acceptance_count: Nombre d'acceptations
            - enrollment_count: Nombre d'inscriptions finales
            - acceptance_rate: Taux d'acceptation
            - enrollment_rate: Taux d'inscription
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_school_performance_metrics(db, session_id=session_id, current_user=current_user)

@router.get(
    "/comprehensive-dashboard",
    response_model=stats_schemas.ComprehensiveDashboardStatistics,
    summary="Get comprehensive dashboard statistics"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_comprehensive_dashboard(
    school_id: Optional[int] = Query(None, description="Filter by school ID"),
    student_id: Optional[int] = Query(None, description="Filter by student ID"),
    session_id: Optional[int] = Query(None, description="Filter by session ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère toutes les statistiques système dans un tableau de bord complet.
    
    Cette fonction fournit une vue d'ensemble complète de toutes les métriques du système,
    incluant les statistiques d'inscription, les taux de conversion, les analyses financières,
    les distributions géographiques et les performances des écoles.
    
    Args:
        school_id (Optional[int]): ID de l'école pour filtrer les résultats (optionnel).
        student_id (Optional[int]): ID de l'étudiant pour filtrer les résultats (optionnel).
        session_id (Optional[int]): ID de la session académique pour filtrer (optionnel).
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        stats_schemas.ComprehensiveDashboardStatistics: Objet contenant toutes les statistiques avec :
            - registration_stats: Statistiques d'inscription
            - conversion_rates: Taux de conversion entre étapes
            - financial_analytics: Données financières
            - geographic_distributions: Répartitions par pays
            - school_performance: Performances des écoles
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_comprehensive_dashboard_statistics(
        db, 
        school_id=school_id, 
        student_id=student_id, 
        session_id=session_id
    )

@router.get(
    "/dashboard",
    response_model=stats_schemas.DashboardStatistics,
    summary="Get basic dashboard statistics"
)
#@require_permissions([PermissionEnum.READ_STATISTICS])
def get_dashboard_statistics(
    school_id: Optional[int] = Query(None, description="Filter by school ID"),
    student_id: Optional[int] = Query(None, description="Filter by student ID"),
    session_id: Optional[int] = Query(None, description="Filter by session ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les statistiques principales du tableau de bord.
    
    Cette fonction fournit les indicateurs clés du système sous forme synthétique,
    permettant un aperçu rapide de l'état des inscriptions et des distributions.
    
    Args:
        school_id (Optional[int]): ID de l'école pour filtrer les résultats (optionnel).
        student_id (Optional[int]): ID de l'étudiant pour filtrer les résultats (optionnel).
        session_id (Optional[int]): ID de la session académique pour filtrer (optionnel).
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        stats_schemas.DashboardStatistics: Objet contenant les statistiques principales avec :
            - registration_summary: Résumé des inscriptions
            - status_distribution: Répartition par statut
            - enrollment_count: Nombre d'inscriptions finalisées
            - program_distribution: Répartition par programme
            - country_distribution: Répartition par pays
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_dashboard_statistics(
        db, 
        school_id=school_id, 
        student_id=student_id, 
        session_id=session_id
    )

# School Admin endpoints
@router.get(
    "/school-dashboard",
    response_model=stats_schemas.ComprehensiveSchoolDashboard,
    summary="Get comprehensive school dashboard statistics"
)
#@require_permissions([PermissionEnum.READ_SCHOOL_STATISTICS])
def get_school_dashboard(
    session_id: Optional[int] = Query(None, description="Filter by session ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les statistiques complètes pour le tableau de bord d'une école.
    
    Cette fonction fournit une analyse détaillée des performances et statistiques
    d'une école spécifique, incluant les données financières, démographiques et académiques.
    
    Args:
        session_id (Optional[int]): ID de la session académique pour filtrer (optionnel).
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Administrateur de l'école authentifié.
    
    Returns:
        stats_schemas.ComprehensiveSchoolDashboard: Objet contenant :
            - school_overview: Vue d'ensemble de l'école
            - financial_stats: Statistiques financières
            - student_demographics: Données démographiques des étudiants
            - program_performance: Performances par programme
            - conversion_funnel: Taux de conversion entre étapes
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'est pas administrateur de l'école
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_comprehensive_school_dashboard(
        db, 
        admin_id=current_user.id, 
        session_id=session_id
    )

# @router.get(
#     "/school-dashboard/",#{school_id}",
#     response_model=stats_schemas.ComprehensiveSchoolDashboard,
#     summary="Get comprehensive statistics for a specific school"
# )
# #@require_permissions([PermissionEnum.READ_STATISTICS])
# def get_specific_school_dashboard(
#     # school_id: int,
#     session_id: Optional[int] = Query(None, description="Filter by session ID"),
#     db: Session = Depends(get_db),
#     current_user: user_schemas.User = Depends(get_current_user)
# ):
#     """
#     Get comprehensive dashboard statistics for a specific school.
    
#     This endpoint is accessible only to TLS administrators and provides a complete
#     view of statistics for the specified school.
    
#     **Parameters:**
#     - **school_id**: ID of the school to get statistics for
#     - **session_id** (optional): Filter by specific academic session
#     """
#     # This requires creating a new function in the service
#     return statistic_service.get_school_administrator_dashboard(
#         db, 
#         admin_id=current_user.id, 
#         session_id=session_id
#     )

@router.get(
    "/school/{school_id}/country-distribution",
    response_model=list[stats_schemas.CountryDistribution],
    summary="Get student distribution by country for a school"
)
#@require_permissions([PermissionEnum.READ_SCHOOL_STATISTICS, PermissionEnum.READ_STATISTICS], _or=True)
def get_school_country_distribution(
    school_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la distribution des étudiants par pays pour une école spécifique.
    
    Cette fonction analyse la répartition géographique des étudiants d'une école donnée,
    fournissant des statistiques par pays d'origine des étudiants.
    
    Args:
        school_id (int): Identifiant unique de l'école à analyser.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        list[stats_schemas.CountryDistribution]: Liste des pays avec :
            - country_code: Code du pays
            - country_name: Nom du pays
            - student_count: Nombre d'étudiants
            - percentage: Pourcentage du total
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas accès aux statistiques de cette école
            - 404 si l'école n'existe pas
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_student_distribution_by_country_for_school(db, school_id=school_id)

# Student endpoints
@router.get(
    "/student-dashboard",
    response_model=stats_schemas.StudentDashboardStatistics,
    summary="Get dashboard statistics for current student"
)
def get_student_dashboard(
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupère les statistiques personnelles de l'étudiant connecté.
    
    Cette fonction fournit un aperçu complet du parcours de l'étudiant,
    incluant ses informations personnelles, le statut de ses candidatures,
    ses paiements et l'état de soumission de ses documents.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_student (student_schemas.Student): Étudiant authentifié.
    
    Returns:
        stats_schemas.StudentDashboardStatistics: Objet contenant :
            - student_info: Informations personnelles de l'étudiant
            - applications: Liste des candidatures avec statuts
            - payments: État des paiements
            - documents: Statut des documents requis
    
    Raises:
        HTTPException:
            - 401 si l'étudiant n'est pas authentifié
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_student_dashboard_statistics(db, student_id=current_student.id)

@router.get(
    "/student-dashboard/{student_id}",
    response_model=stats_schemas.StudentDashboardStatistics,
    summary="Get dashboard statistics for a specific student"
)
#@require_permissions([PermissionEnum.READ_STATISTICS, PermissionEnum.READ_STUDENT, PermissionEnum.READ_STUDENT_SA], _or=True)
def get_specific_student_dashboard(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les statistiques d'un étudiant spécifique (pour administrateurs).
    
    Cette fonction permet aux administrateurs d'accéder au tableau de bord
    personnel d'un étudiant, incluant ses candidatures, paiements et documents.
    
    Args:
        student_id (int): Identifiant unique de l'étudiant à consulter.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Administrateur authentifié.
    
    Returns:
        stats_schemas.StudentDashboardStatistics: Objet contenant :
            - student_info: Informations de l'étudiant
            - applications: Candidatures et statuts
            - payments: Historique des paiements
            - documents: Documents soumis
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si l'étudiant n'existe pas
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_student_dashboard_statistics(db, student_id=student_id)

@router.get(
    "/application-status",
    response_model=list[stats_schemas.ApplicationStatus],
    summary="Get application status for current student"
)
def get_application_status(
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupère le statut de toutes les candidatures de l'étudiant connecté.
    
    Cette fonction liste l'ensemble des candidatures soumises par l'étudiant,
    avec le détail de leur progression dans le processus d'admission.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_student (student_schemas.Student): Étudiant authentifié.
    
    Returns:
        list[stats_schemas.ApplicationStatus]: Liste des candidatures avec :
            - application_id: Identifiant de la candidature
            - program_name: Nom du programme
            - school_name: Nom de l'école
            - status: Statut actuel
            - submission_date: Date de soumission
            - decision_date: Date de décision (si applicable)
    
    Raises:
        HTTPException:
            - 401 si l'étudiant n'est pas authentifié
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_application_status_for_student(db, student_id=current_student.id)

@router.get("/payment/yearly-breakup", response_model=stats_schemas.YearlyBreakupStatistics) 
def get_yearly_breakup_statistics(
    db: Session = Depends(get_db),
    year: Optional[int] = None,
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la répartition annuelle des revenus financiers.
    
    Cette fonction analyse les revenus du système par année,
    fournissant une ventilation détaillée par type de paiement
    et période (trimestres, semestres).
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        year (Optional[int]): Année spécifique à analyser (optionnel).
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        stats_schemas.YearlyBreakupStatistics: Objet contenant :
            - total_amount: Montant total sur la période
            - yearly_breakdown: Répartition par année
            - quarterly_breakdown: Répartition par trimestre
            - payment_type_distribution: Répartition par type de paiement
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_yearly_breakup_statistics(db, year)

@router.get("/payment/monthly-earnings", response_model=stats_schemas.MonthlyEarningsStatistics)       
def get_monthly_earnings_statistics(
    db: Session = Depends(get_db),
    year: Optional[int] = None,
    month: Optional[int] = None,
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les statistiques mensuelles des revenus financiers.
    
    Cette fonction fournit une analyse détaillée des revenus par mois,
    avec possibilité de filtrer par année et mois spécifiques.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        year (Optional[int]): Année spécifique à analyser (optionnel).
        month (Optional[int]): Mois spécifique à analyser (optionnel).
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        stats_schemas.MonthlyEarningsStatistics: Objet contenant :
            - monthly_totals: Montants mensuels
            - year_to_date: Cumul annuel
            - month_on_month_growth: Croissance mensuelle
            - comparison_to_previous_year: Comparaison année précédente
    
    Raises:
        HTTPException:
            - 400 si les paramètres de date sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_monthly_earnings_statistics(db, year, month)

@router.get("/payment/profit-by-country", response_model=stats_schemas.ProfitByCountryStatistics)
def get_profit_by_country_statistics(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la répartition des bénéfices par pays.
    
    Cette fonction analyse la rentabilité du système par pays d'origine des étudiants,
    fournissant des insights sur les marchés les plus performants.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        stats_schemas.ProfitByCountryStatistics: Objet contenant :
            - countries: Liste des pays avec bénéfices
            - total_profit: Bénéfice total
            - top_performing_countries: Pays les plus performants
            - profit_margins: Marges par pays
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistic_service.get_profit_by_country_statistics(db)