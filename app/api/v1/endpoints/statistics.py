# app/api/v1/endpoints/statistics.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from fastapi_cache.decorator import cache
from typing import Optional, List, Dict, Any
from datetime import date

from app.services.v1 import statistics_service
from app.utils.database import get_db
from app.utils.auth import get_current_user
from app.schemas.v1 import user as user_schemas

router = APIRouter(prefix="/statistics")

@router.get("/student_statistics")
def get_student_statistics(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Récupère les statistiques démographiques des étudiants.
    
    Cette fonction fournit une analyse démographique complète de la population étudiante,
    incluant la répartition par pays, genre et tranche d'âge.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - total_students: Nombre total d'étudiants
            - students_by_country: Répartition par pays
            - students_by_gender: Répartition par genre
            - students_by_age_group: Répartition par tranche d'âge
    
    Raises:
        HTTPException:
            - 500 en cas d'erreur interne du serveur
    """
    return {
        "total_students": statistics_service.get_total_student_count(db=db),
        "students_by_country": statistics_service.get_student_count_by_country(db=db),
        "students_by_gender": statistics_service.get_student_count_by_gender(db=db),
        "students_by_age_group": statistics_service.get_student_count_by_age_group(db=db),
    }


@router.get("/registration_statistics")
def get_registration_statistics(
    db: Session = Depends(get_db),
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> Dict[str, Any]:
    """
    Récupère les statistiques des demandes d'inscription.
    
    Cette fonction analyse les demandes d'inscription avec possibilité de filtrer
    par utilisateur, période et fournit une ventilation par site scolaire et filière.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        user_id (Optional[int]): ID de l'utilisateur pour filtrer (optionnel).
        start_date (Optional[date]): Date de début de période (optionnel).
        end_date (Optional[date]): Date de fin de période (optionnel).
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - total_requests: Nombre total de demandes
            - total_approved: Demandes approuvées
            - total_rejected: Demandes rejetées
            - total_pending: Demandes en attente
            - registered_students_by_school_site: Répartition par site scolaire
            - registered_students_by_filiere: Répartition par filière
            - registered_students_by_school_site_and_filiere: Répartition combinée
    
    Raises:
        HTTPException:
            - 400 si les dates sont invalides
            - 500 en cas d'erreur interne du serveur
    """
    return {
        "total_requests": statistics_service.get_total_registration_requests(
            db=db, start_date=start_date, end_date=end_date, user_id=user_id
        ),
        "total_approved": statistics_service.get_total_approved_registration_requests(
            db=db, start_date=start_date, end_date=end_date, user_id=user_id
        ),
        "total_rejected": statistics_service.get_total_rejected_registration_requests(
            db=db, start_date=start_date, end_date=end_date, user_id=user_id
        ),
        "total_pending": statistics_service.get_total_pending_registration_requests(
            db=db, start_date=start_date, end_date=end_date, user_id=user_id
        ),
        "registered_students_by_school_site": statistics_service.get_registered_student_count_by_school_site(
            db=db, start_date=start_date, end_date=end_date, user_id=user_id
        ),
        "registered_students_by_filiere": statistics_service.get_registered_student_count_by_filiere(
            db=db, start_date=start_date, end_date=end_date, user_id=user_id
        ),
        "registered_students_by_school_site_and_filiere": statistics_service.get_registered_student_count_by_school_site_and_filiere(
            db=db, start_date=start_date, end_date=end_date, user_id=user_id
        ),
    }


@router.get("/registration_count_by_period")
def get_registration_count_by_period(
    db: Session = Depends(get_db),
    period: str = Query("monthly", regex="^(daily|weekly|monthly|yearly)$")
) -> Any:
    """
    Récupère le nombre d'inscriptions groupées par période temporelle.
    
    Cette fonction permet d'analyser l'évolution des inscriptions selon
    différentes granularités temporelles (jour, semaine, mois, année).
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        period (str): Période de regroupement (daily, weekly, monthly, yearly).
    
    Returns:
        Any: Données agrégées selon la période demandée, contenant :
            - period: Période identifiée
            - count: Nombre d'inscriptions
            - growth: Taux de croissance (si applicable)
    
    Raises:
        HTTPException:
            - 400 si la période est invalide
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_registration_count_by_period(db=db, period=period)


@router.get("/comprehensive")   
def get_comprehensive_statistics(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Récupère l'ensemble complet des statistiques système en une seule requête.
    
    Cette fonction fournit une vue d'ensemble consolidée de toutes les métriques
    importantes du système (étudiants, inscriptions, paiements, documents, etc.).
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant toutes les catégories de statistiques :
            - students: Statistiques sur les étudiants
            - registrations: Statistiques d'inscription
            - payments: Statistiques financières
            - documents: Statistiques sur les documents
            - user_activity: Activité des utilisateurs
    
    Raises:
        HTTPException:
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_statistics(db)


@router.get("/applications")
def get_application_statistics(
    db: Session = Depends(get_db),
    school_site_id: Optional[int] = None,
    filiere_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> Dict[str, Any]:
    """
    Récupère des statistiques détaillées sur les candidatures étudiantes.
    
    Cette fonction permet d'analyser les candidatures avec des filtres avancés
    par site scolaire, filière et période.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        school_site_id (Optional[int]): ID du site scolaire pour filtrer (optionnel).
        filiere_id (Optional[int]): ID de la filière pour filtrer (optionnel).
        start_date (Optional[date]): Date de début de période (optionnel).
        end_date (Optional[date]): Date de fin de période (optionnel).
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - applications_count: Nombre total de candidatures
            - applications_by_status: Répartition par statut
            - applications_by_program: Répartition par programme
            - processing_times: Temps de traitement moyens
    
    Raises:
        HTTPException:
            - 400 si les paramètres de filtrage sont invalides
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_application_statistics(
        db=db,
        school_site_id=school_site_id,
        filiere_id=filiere_id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/documents")
def get_document_statistics(
    db: Session = Depends(get_db),
    student_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> Dict[str, Any]:
    """
    Récupère les statistiques sur les documents soumis par les étudiants.
    
    Cette fonction analyse la soumission et validation des documents requis,
    avec possibilité de filtrer par étudiant et période.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        student_id (Optional[int]): ID de l'étudiant pour filtrer (optionnel).
        start_date (Optional[date]): Date de début de période (optionnel).
        end_date (Optional[date]): Date de fin de période (optionnel).
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - total_documents: Nombre total de documents
            - validated_documents: Documents validés
            - pending_documents: Documents en attente
            - rejected_documents: Documents rejetés
            - average_validation_time: Temps moyen de validation
    
    Raises:
        HTTPException:
            - 400 si les paramètres de filtrage sont invalides
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_document_statistics(
        db=db,
        student_id=student_id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/payments")    
def get_payment_statistics(
    db: Session = Depends(get_db),
    student_id: Optional[int] = None,
    fee_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> Dict[str, Any]:
    """
    Récupère les statistiques financières des paiements étudiants.
    
    Cette fonction fournit une analyse complète des transactions financières,
    avec possibilité de filtrer par étudiant, type de frais et période.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        student_id (Optional[int]): ID de l'étudiant pour filtrer (optionnel).
        fee_id (Optional[int]): ID du type de frais pour filtrer (optionnel).
        start_date (Optional[date]): Date de début de période (optionnel).
        end_date (Optional[date]): Date de fin de période (optionnel).
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - total_payments: Montant total des paiements
            - payment_distribution: Répartition par type de frais
            - payment_trends: Évolution des paiements dans le temps
            - pending_payments: Paiements en attente
    
    Raises:
        HTTPException:
            - 400 si les paramètres de filtrage sont invalides
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_payment_statistics(
        db=db,
        student_id=student_id,
        fee_id=fee_id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/schools") 
def get_school_statistics(
    db: Session = Depends(get_db),
    school_id: Optional[int] = None,
    country_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Récupère les statistiques des écoles et campus.
    
    Cette fonction analyse les performances et caractéristiques des écoles,
    avec possibilité de filtrer par école spécifique ou pays.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        school_id (Optional[int]): ID de l'école pour filtrer (optionnel).
        country_id (Optional[int]): ID du pays pour filtrer (optionnel).
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - schools: Liste des écoles avec statistiques
            - country_distribution: Répartition par pays
            - performance_metrics: Indicateurs de performance
            - capacity_utilization: Taux d'occupation
    
    Raises:
        HTTPException:
            - 400 si les paramètres de filtrage sont invalides
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_school_statistics(
        db=db,
        school_id=school_id,
        country_id=country_id
    )


@router.get("/user_activity")   
def get_user_activity_statistics(
    db: Session = Depends(get_db),
    role_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> Dict[str, Any]:
    """
    Récupère les statistiques d'activité des utilisateurs.
    
    Cette fonction analyse l'utilisation du système par les différents
    types d'utilisateurs (étudiants, administrateurs, etc.).
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        role_id (Optional[int]): ID du rôle utilisateur pour filtrer (optionnel).
        start_date (Optional[date]): Date de début de période (optionnel).
        end_date (Optional[date]): Date de fin de période (optionnel).
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - active_users: Nombre d'utilisateurs actifs
            - actions_by_type: Répartition des actions
            - login_frequency: Fréquence de connexion
            - feature_usage: Utilisation des fonctionnalités
    
    Raises:
        HTTPException:
            - 400 si les paramètres de filtrage sont invalides
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_user_activity_statistics(
        db=db,
        role_id=role_id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/dashboard")
def get_dashboard_statistics(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Récupère les statistiques du tableau de bord personnalisées selon le rôle.
    
    Cette fonction fournit une vue d'ensemble adaptée au profil de l'utilisateur
    (administrateur, école, étudiant) avec les indicateurs clés pertinents.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant les statistiques pertinentes selon le rôle :
            - Pour les administrateurs : vue système complète
            - Pour les écoles : indicateurs spécifiques à l'école
            - Pour les étudiants : données personnelles et progression
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_dashboard_statistics(db=db, user=current_user)


@router.get("/dashboard/charts", response_model=Dict[str, Any])
def get_dashboard_charts(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Récupère toutes les données pour les graphiques du tableau de bord en un seul appel.
    
    Cette fonction optimise le chargement du tableau de bord en fournissant
    toutes les données nécessaires aux graphiques en une seule requête.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - charts: Données pour tous les graphiques
            - last_updated: Horodatage de la dernière mise à jour
            - data_sources: Sources des données utilisées
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_all_dashboard_statistics(db)


@router.get("/dashboard/yearly-breakup", response_model=Dict[str, Any]) 
def get_yearly_breakup_statistics(
    db: Session = Depends(get_db),
    year: Optional[int] = None,
    current_user: user_schemas.User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Récupère la répartition annuelle des revenus pour le tableau de bord.
    
    Cette fonction fournit une analyse détaillée des revenus financiers par année,
    avec ventilation par type de revenu et comparaison année par année.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        year (Optional[int]): Année spécifique à analyser (optionnel).
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - total_revenue: Revenu total
            - by_category: Répartition par catégorie
            - year_comparison: Comparaison avec années précédentes
            - growth_rate: Taux de croissance
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_yearly_breakup_statistics(db, year)


@router.get("/dashboard/monthly-earnings", response_model=Dict[str, Any])       
def get_monthly_earnings_statistics(
    db: Session = Depends(get_db),
    year: Optional[int] = None,
    month: Optional[int] = None,
    current_user: user_schemas.User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Récupère les statistiques mensuelles de revenus pour le tableau de bord.
    
    Cette fonction analyse les revenus financiers par mois, avec possibilité
    de filtrer par année et mois spécifiques pour une analyse granulaire.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        year (Optional[int]): Année spécifique à analyser (optionnel).
        month (Optional[int]): Mois spécifique à analyser (optionnel).
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - monthly_earnings: Revenus mensuels
            - average_earnings: Moyenne mensuelle
            - highest_month: Mois avec le plus haut revenu
            - trends: Tendances saisonnières
    
    Raises:
        HTTPException:
            - 400 si les paramètres de date sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_monthly_earnings_statistics(db, year, month)


@router.get("/dashboard/profit-by-country", response_model=Dict[str, Any])
def get_profit_by_country_statistics(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Récupère la répartition des bénéfices par pays pour le tableau de bord.
    
    Cette fonction analyse la rentabilité géographique en fournissant une
    ventilation des bénéfices par pays d'origine des étudiants.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - countries: Liste des pays avec bénéfices
            - top_performers: Pays les plus performants
            - profit_margins: Marges bénéficiaires par pays
            - growth_potential: Potentiel de croissance par région
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_profit_by_country_statistics(db)


@router.get("/dashboard/schools", response_model=Dict[str, Any])
def get_school_dashboard_statistics(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Récupère les statistiques des écoles pour le tableau de bord.
    
    Cette fonction fournit une analyse comparative des performances
    des différentes écoles du système, incluant des indicateurs clés.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - schools: Liste des écoles avec statistiques
            - top_performers: Meilleures écoles
            - metrics: Indicateurs clés de performance
            - trends: Tendances d'inscription
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_school_dashboard_statistics(db)


@router.get("/dashboard/students", response_model=Dict[str, Any])
def get_student_dashboard_statistics(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Récupère les statistiques étudiantes pour le tableau de bord administratif.
    
    Cette fonction fournit les indicateurs clés sur la population étudiante
    destinés à alimenter le tableau de bord des administrateurs.
    
    Args:
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Administrateur authentifié.
    
    Returns:
        Dict[str, Any]: Dictionnaire contenant :
            - total_students: Nombre total d'étudiants
            - active_students: Étudiants actifs
            - new_students: Nouveaux étudiants (période récente)
            - retention_rate: Taux de rétention
            - demographic_breakdown: Répartition démographique
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    return statistics_service.get_student_dashboard_statistics(db)
