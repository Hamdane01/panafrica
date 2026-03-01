from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class EnrollmentValidationRequest(BaseModel):
    """
    Schéma de requête pour valider l'inscription d'un étudiant.
    """
    student_id: int = Field(..., gt=0, description="Identifiant de l'étudiant")
    school_site_id: int = Field(..., gt=0, description="Identifiant du site d'école")
    session_id: Optional[int] = Field(None, gt=0, description="Identifiant de la session académique (optionnel)")

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "student_id": 123,
                "school_site_id": 456,
                "session_id": 789
            }
        }


class ReviewData(BaseModel):
    """
    Schéma pour les données de review.
    """
    id: int = Field(..., description="Identifiant de la review")
    rating: float = Field(..., description="Note donnée (1.0 à 5.0)")
    comment: Optional[str] = Field(None, description="Commentaire de la review")
    is_active: bool = Field(..., description="Statut actif de la review")
    created_at: Optional[str] = Field(None, description="Date de création")
    updated_at: Optional[str] = Field(None, description="Date de dernière mise à jour")

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "rating": 4.5,
                "comment": "Excellente école avec un bon encadrement",
                "is_active": True,
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }


class EnrollmentValidationResponse(BaseModel):
    """
    Schéma de réponse pour la validation d'inscription d'étudiant.
    """
    student_id: int = Field(..., description="Identifiant de l'étudiant")
    school_site_id: int = Field(..., description="Identifiant du site d'école")
    has_valid_enrollment: bool = Field(..., description="Indique si l'étudiant a une inscription valide")
    is_reviewed: bool = Field(default=False, description="Indique si l'étudiant a déjà donné une review")
    review: Optional[ReviewData] = Field(None, description="Données de la review si elle existe")
    message: str = Field(..., description="Message explicatif du résultat")

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "student_id": 123,
                "school_site_id": 456,
                "has_valid_enrollment": True,
                "is_reviewed": True,
                "review": {
                    "id": 1,
                    "rating": 4.5,
                    "comment": "Excellente école",
                    "is_active": True,
                    "created_at": "2024-01-15T10:30:00",
                    "updated_at": "2024-01-15T10:30:00"
                },
                "message": "L'étudiant a une inscription valide dans ce site d'école."
            }
        }


class EnrollmentDetailsResponse(BaseModel):
    """
    Schéma de réponse détaillée pour la validation d'inscription d'étudiant.
    """
    student_id: int = Field(..., description="Identifiant de l'étudiant")
    school_site_id: int = Field(..., description="Identifiant du site d'école")
    has_valid_enrollment: bool = Field(..., description="Indique si l'étudiant a une inscription valide")
    enrollment_status: Optional[str] = Field(None, description="Statut d'inscription actuel")
    total_applications: int = Field(..., description="Nombre total de candidatures")
    accepted_count: int = Field(..., description="Nombre de candidatures acceptées")
    enrolled_count: int = Field(..., description="Nombre d'inscriptions finalisées")
    is_reviewed: bool = Field(default=False, description="Indique si l'étudiant a déjà donné une review")
    review: Optional[ReviewData] = Field(None, description="Données de la review si elle existe")
    message: str = Field(..., description="Message explicatif du résultat")

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "student_id": 123,
                "school_site_id": 456,
                "has_valid_enrollment": True,
                "enrollment_status": "Enrolled",
                "total_applications": 2,
                "accepted_count": 1,
                "enrolled_count": 1,
                "is_reviewed": True,
                "review": {
                    "id": 1,
                    "rating": 4.5,
                    "comment": "Excellente école avec un bon encadrement",
                    "is_active": True,
                    "created_at": "2024-01-15T10:30:00",
                    "updated_at": "2024-01-15T10:30:00"
                },
                "message": "Détails d'inscription récupérés. Statut actuel : Enrolled"
            }
        }


class StudentEnrollmentSummary(BaseModel):
    """
    Schéma pour un résumé d'inscription d'étudiant.
    """
    student_id: int = Field(..., description="Identifiant de l'étudiant")
    school_site_id: int = Field(..., description="Identifiant du site d'école")
    school_site_name: Optional[str] = Field(None, description="Nom du site d'école")
    enrollment_status: str = Field(..., description="Statut d'inscription")
    application_date: Optional[str] = Field(None, description="Date de candidature")
    last_updated: Optional[str] = Field(None, description="Dernière mise à jour")
    is_reviewed: bool = Field(default=False, description="Indique si l'étudiant a déjà donné une review")
    review: Optional[ReviewData] = Field(None, description="Données de la review si elle existe")

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "student_id": 123,
                "school_site_id": 456,
                "school_site_name": "Campus Paris",
                "enrollment_status": "Enrolled",
                "application_date": "2024-01-15",
                "last_updated": "2024-02-01",
                "is_reviewed": False,
                "review": None
            }
        }


class BulkEnrollmentValidationRequest(BaseModel):
    """
    Schéma pour valider plusieurs inscriptions à la fois.
    """
    validations: list[EnrollmentValidationRequest] = Field(
        ..., 
        description="Liste des validations à effectuer",
        min_items=1,
        max_items=100
    )

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "validations": [
                    {
                        "student_id": 123,
                        "school_site_id": 456,
                        "session_id": 789
                    },
                    {
                        "student_id": 124,
                        "school_site_id": 456,
                        "session_id": 789
                    }
                ]
            }
        }


class BulkEnrollmentValidationResponse(BaseModel):
    """
    Schéma de réponse pour la validation en lot.
    """
    total_processed: int = Field(..., description="Nombre total de validations traitées")
    successful_validations: int = Field(..., description="Nombre de validations réussies")
    failed_validations: int = Field(..., description="Nombre de validations échouées")
    results: list[EnrollmentValidationResponse] = Field(..., description="Résultats détaillés")

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "total_processed": 2,
                "successful_validations": 2,
                "failed_validations": 0,
                "results": [
                    {
                        "student_id": 123,
                        "school_site_id": 456,
                        "has_valid_enrollment": True,
                        "is_reviewed": True,
                        "review": {
                            "id": 1,
                            "rating": 4.5,
                            "comment": "Excellente école",
                            "is_active": True,
                            "created_at": "2024-01-15T10:30:00",
                            "updated_at": "2024-01-15T10:30:00"
                        },
                        "message": "L'étudiant a une inscription valide dans ce site d'école."
                    },
                    {
                        "student_id": 124,
                        "school_site_id": 456,
                        "has_valid_enrollment": False,
                        "is_reviewed": False,
                        "review": None,
                        "message": "L'étudiant n'a pas d'inscription valide dans ce site d'école."
                    }
                ]
            }
        }


class EnrollmentStatistics(BaseModel):
    """
    Schéma pour les statistiques d'inscription.
    """
    school_site_id: int = Field(..., description="Identifiant du site d'école")
    total_students: int = Field(..., description="Nombre total d'étudiants")
    valid_enrollments: int = Field(..., description="Inscriptions valides")
    pending_applications: int = Field(..., description="Candidatures en attente")
    accepted_applications: int = Field(..., description="Candidatures acceptées")
    enrolled_students: int = Field(..., description="Étudiants inscrits")
    validation_rate: float = Field(..., description="Taux de validation (%)")
    reviewed_students: int = Field(default=0, description="Étudiants ayant donné une review")
    review_rate: float = Field(default=0.0, description="Taux de review (%)")

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "school_site_id": 456,
                "total_students": 150,
                "valid_enrollments": 120,
                "pending_applications": 25,
                "accepted_applications": 95,
                "enrolled_students": 80,
                "validation_rate": 80.0,
                "reviewed_students": 60,
                "review_rate": 75.0
            }
        }