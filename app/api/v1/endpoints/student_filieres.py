from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import student_filiere_service
from app.utils.database import get_db
from app.schemas.v1 import student_filiere as student_filiere_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import student as student_schemas
from app.utils.auth import get_current_user, get_current_student

from typing import Optional

from app.utils.enums.permissions_enum import PermissionEnum


router = APIRouter(prefix="/student_filieres")

#open
@router.post("/", response_model=list[student_filiere_schemas.StudentFiliere])
def request_student_filiere(
    student_filiere: student_filiere_schemas.StudentFiliereInput,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Enregistrer une demande d'inscription à des filières pour un étudiant.

    Cet endpoint permet à un étudiant authentifié de soumettre une demande d'inscription
    à une ou plusieurs filières dans un établissement scolaire donné.

    Args:
        student_filiere (StudentFiliereInput): 
            Objet contenant:
            - student_id (int): ID de l'étudiant
            - school_site_id (int): ID de l'établissement scolaire
            - filiere_ids (List[int]): Liste des IDs des filières demandées
        db (Session): 
            Session de base de données SQLAlchemy
        current_student (Student): 
            Étudiant authentifié (doit correspondre au student_id)

    Returns:
        List[StudentFiliere]: 
            Liste des demandes d'inscription créées, contenant pour chaque filière:
            - id (int): ID de la demande
            - student_id (int): ID de l'étudiant
            - filiere_id (int): ID de la filière
            - status (str): Statut de la demande
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 400: Données invalides ou filières non spécifiées
            - 401: Étudiant non authentifié
            - 403: L'étudiant ne correspond pas au student_id
            - 404: Établissement ou filière(s) non trouvée(s)
            - 422: Erreur de validation des données
    """
    return student_filiere_service.request_student_filiere(
        db=db, student_filiere=student_filiere, current_student=current_student
    )


# @router.get(
#     "/get_by_student_id/{student_id}",
#     response_model=list[student_filiere_schemas.StudentFiliere],
# )
# def read_student_filieres(
#     student_id: int,
#     skip: Optional[int] = Query(None, description="Number of records to skip"),
#     limit: Optional[int] = Query(
#         None, description="Maximum number of records to retrieve"
#     ),
#     db: Session = Depends(get_db),
#     current_user: user_schemas.User = Depends(
#         get_current_user
#     ),  # Inject the current user
# ):
#     """ Get student's registration requests by student_id
#     ---------------------------------------------------------
#     Endpoint to retrieve all registration requests for a specific student.
    
#     Inputs:
#     - `student_id` (int): The ID of the student.
#     - `skip` (int, optional): The number of records to skip (default is 0).
#     - `limit` (int, optional): The maximum number of records to return (default is 10).
    
#     Output:
#     - Returns a list of student filieres as `StudentFiliere` schemas. """
#     student_filieres = student_filiere_service.get_student_filieres(
#         db,
#         student_id=student_id,
#         skip=skip,
#         limit=limit,
#         current_user=current_user,
#     )
#     return student_filieres

#admin school
@router.get("/", response_model=list[student_filiere_schemas.StudentFiliere])
@require_permissions([PermissionEnum.READ_STUDENT_FILIERE_SA, PermissionEnum.READ_STUDENT_FILIERE,PermissionEnum.READ_STUDENT_FILIERE_SO,PermissionEnum.READ_STUDENT_FILIERE_M,PermissionEnum.READ_STUDENT_FILIERE_E, PermissionEnum.READ_FILIERE], _or=True)
def read_all_student_filieres(
    search: Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),
):
    """
    Récupérer toutes les demandes d'inscription aux filières (admin).

    Cet endpoint permet aux administrateurs de récupérer toutes les demandes
    d'inscription aux filières, avec pagination et recherche.
    Nécessite une des permissions READ_STUDENT_FILIERE_*.

    Args:
        search (Optional[str]): Terme de recherche pour filtrer les résultats
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner
        db (Session): Session de base de données SQLAlchemy
        current_user (User): Administrateur authentifié

    Returns:
        List[StudentFiliere]: 
            Liste des demandes contenant pour chacune:
            - id (int): ID de la demande
            - student_id (int): ID de l'étudiant
            - filiere_id (int): ID de la filière
            - status (str): Statut (pending/validated/rejected)
            - created_at (datetime): Date de création
            - student (Student): Informations de l'étudiant
            - filiere (Filiere): Détails de la filière

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    student_filieres = student_filiere_service.get_all_student_filieres(
        db,search=search, skip=skip, limit=limit, current_user=current_user
    )
    return student_filieres


#student
@router.get(
    "/get_by_student", response_model=list[student_filiere_schemas.StudentFiliere]
)
def read_all_student_filieres_by_student(
    search: Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Récupérer les demandes d'inscription d'un étudiant.

    Cet endpoint permet à un étudiant authentifié de récupérer toutes ses propres
    demandes d'inscription aux filières, avec pagination et recherche.

    Args:
        search (Optional[str]): Terme de recherche pour filtrer les résultats
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner
        db (Session): Session de base de données SQLAlchemy
        current_student (Student): Étudiant authentifié

    Returns:
        List[StudentFiliere]: 
            Liste des demandes contenant pour chacune:
            - id (int): ID de la demande
            - student_id (int): ID de l'étudiant
            - filiere_id (int): ID de la filière
            - status (str): Statut (pending/validated/rejected)
            - created_at (datetime): Date de création
            - filiere (Filiere): Détails de la filière

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 500: Erreur serveur interne
    """
    student_filieres = student_filiere_service.get_all_student_filieres(
        db,search=search, skip=skip, limit=limit, current_student=current_student
    )
    return student_filieres


#admin school
@router.post("/search", response_model=list[student_filiere_schemas.StudentFiliere])
@require_permissions([PermissionEnum.READ_STUDENT_FILIERE_SA, PermissionEnum.READ_STUDENT_FILIERE,PermissionEnum.READ_STUDENT_FILIERE_SO,PermissionEnum.READ_STUDENT_FILIERE_M,PermissionEnum.READ_STUDENT_FILIERE_E, PermissionEnum.READ_FILIERE], _or=True)
def search_student_filieres(
    search_student_filiere: student_filiere_schemas.SearchStudentFilieresInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),
):
    """
    Rechercher et filtrer les demandes d'inscription aux filières (admin).

    Cet endpoint permet aux administrateurs de rechercher et filtrer les demandes
    d'inscription avec des critères avancés. Nécessite une des permissions READ_STUDENT_FILIERE_*.

    Args:
        search_student_filiere (SearchStudentFilieresInput): 
            Objet contenant les critères de recherche:
            - search (Optional[str]): Terme de recherche général
            - student_id (Optional[int]): ID de l'étudiant
            - gender (Optional[str]): Genre de l'étudiant
            - country_id (Optional[int]): ID du pays
            - nationality_id (Optional[int]): ID de la nationalité
            - city_id (Optional[int]): ID de la ville
            - school_site_id (Optional[int]): ID de l'établissement
            - filiere_id (Optional[int]): ID de la filière
            - domain_id (Optional[int]): ID du domaine
            - training_level_id (Optional[int]): ID du niveau de formation
            - status (Optional[str]): Statut de la demande
            - validated_by_id (Optional[int]): ID du validateur
            - sort_by (Optional[str]): Champ de tri
        skip (Optional[int]): Nombre d'enregistrements à sauter
        limit (Optional[int]): Nombre maximum d'enregistrements
        db (Session): Session de base de données
        current_user (User): Administrateur authentifié

    Returns:
        List[StudentFiliere]: 
            Liste des demandes filtrées avec:
            - Détails complets des demandes
            - Informations étudiant
            - Détails filière
            - Statut et historique

    Raises:
        HTTPException:
            - 400: Paramètres de recherche invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    student_filieres = student_filiere_service.search_student_filieres(
        db,
        search_student_filiere=search_student_filiere,
        skip=skip,
        limit=limit,
        current_user=current_user,
    )
    return student_filieres


#student
@router.post("/student/search", response_model=list[student_filiere_schemas.StudentFiliere])
def search_student_filieres_by_student(
    search_student_filiere: student_filiere_schemas.SearchStudentFilieresInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Rechercher et filtrer les demandes d'inscription d'un étudiant.

    Cet endpoint permet à un étudiant authentifié de rechercher et filtrer ses propres
    demandes d'inscription aux filières avec des critères avancés.

    Args:
        search_student_filiere (SearchStudentFilieresInput): 
            Objet contenant les critères de recherche:
            - search (Optional[str]): Terme de recherche général
            - student_id (Optional[int]): ID de l'étudiant (doit correspondre à current_student)
            - gender (Optional[str]): Genre de l'étudiant
            - country_id (Optional[int]): ID du pays
            - nationality_id (Optional[int]): ID de la nationalité
            - city_id (Optional[int]): ID de la ville
            - school_site_id (Optional[int]): ID de l'établissement
            - filiere_id (Optional[int]): ID de la filière
            - domain_id (Optional[int]): ID du domaine
            - training_level_id (Optional[int]): ID du niveau de formation
            - status (Optional[str]): Statut de la demande
            - sort_by (Optional[str]): Champ de tri
            - order (Optional[str]): Ordre de tri (asc/desc)
        skip (Optional[int]): Nombre d'enregistrements à sauter
        limit (Optional[int]): Nombre maximum d'enregistrements
        db (Session): Session de base de données
        current_student (Student): Étudiant authentifié

    Returns:
        List[StudentFiliere]: 
            Liste des demandes filtrées avec:
            - Détails complets des demandes
            - Informations filière
            - Statut et historique

    Raises:
        HTTPException:
            - 400: Paramètres de recherche invalides
            - 401: Non authentifié
            - 403: Tentative de recherche sur un autre étudiant
            - 500: Erreur serveur interne
    """
    student_filieres = student_filiere_service.search_student_filieres(
        db,
        search_student_filiere=search_student_filiere,
        skip=skip,
        limit=limit,
        current_student=current_student,
    )
    return student_filieres


#student school admin
@router.get(
    "/{student_filiere_id}", response_model=student_filiere_schemas.StudentFiliere
)
def read_student_filiere(student_filiere_id: int, db: Session = Depends(get_db)):
    """
    Récupérer une demande d'inscription spécifique par son ID.

    Cet endpoint permet de récupérer les détails complets d'une demande
    d'inscription à une filière en utilisant son identifiant unique.

    Args:
        student_filiere_id (int): 
            ID de la demande d'inscription (>0)
        db (Session): 
            Session de base de données SQLAlchemy

    Returns:
        StudentFiliere: 
            Objet contenant:
            - id (int): ID de la demande
            - student_id (int): ID de l'étudiant
            - filiere_id (int): ID de la filière
            - status (str): Statut actuel
            - created_at (datetime): Date de création
            - student (Student): Informations de l'étudiant
            - filiere (Filiere): Détails de la filière
            - validation_history (Optional[List[ValidationHistory]]): Historique des validations

    Raises:
        HTTPException:
            - 404: Demande non trouvée
            - 500: Erreur serveur interne
    """
    db_student_filiere = student_filiere_service.get_student_filiere(
        db, student_filiere_id=student_filiere_id
    )
    return db_student_filiere


#admin
@router.delete("/{student_filiere_id}")
@require_permissions([PermissionEnum.DELETE_STUDENT_FILIERE])
def delete_student_filiere(student_filiere_id: int, db: Session = Depends(get_db)):
    """
    Supprimer une demande d'inscription à une filière.

    Cet endpoint permet aux administrateurs de supprimer définitivement une demande
    d'inscription à une filière. Nécessite la permission DELETE_STUDENT_FILIERE.

    Args:
        student_filiere_id (int): 
            ID de la demande à supprimer (>0)
        db (Session): 
            Session de base de données SQLAlchemy

    Returns:
        dict: 
            Message de confirmation contenant:
            - message (str): "Demande supprimée avec succès"
            - id (int): ID de la demande supprimée

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Demande non trouvée
            - 500: Erreur serveur interne
    """
    return student_filiere_service.delete_student_filiere(
        db=db, student_filiere_id=student_filiere_id
    )


#admin
@router.delete("/", response_model=student_filiere_schemas.StudentFiliere)
@require_permissions([PermissionEnum.DELETE_STUDENT_FILIERE])
def delete_multiple_student_filieres(
    student_filiere: student_filiere_schemas.DeleteStudentFiliereInput,
    db: Session = Depends(get_db)
):
    """
    Supprimer plusieurs demandes d'inscription aux filières.

    Cet endpoint permet aux administrateurs de supprimer plusieurs demandes
    d'inscription en une seule opération. Nécessite la permission DELETE_STUDENT_FILIERE.

    Args:
        student_filiere (DeleteStudentFiliereInput): 
            Objet contenant:
            - student_filiere_ids (List[int]): Liste des IDs des demandes à supprimer
            - reason (Optional[str]): Raison de la suppression
        db (Session): 
            Session de base de données SQLAlchemy

    Returns:
        List[StudentFiliere]: 
            Liste des demandes supprimées avec:
            - id (int): ID de la demande
            - student_id (int): ID de l'étudiant
            - filiere_id (int): ID de la filière
            - status (str): Statut avant suppression

    Raises:
        HTTPException:
            - 400: Liste d'IDs vide ou invalide
            - 403: Permissions insuffisantes
            - 404: Une ou plusieurs demandes non trouvées
            - 500: Erreur serveur interne
    """
    return student_filiere_service.delete_multiple_student_filieres(
        db=db, student_filiere=student_filiere
    )

#admin school
@router.put(
    "/{student_filiere_id}", response_model=student_filiere_schemas.StudentFiliere
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_FILIERE_SA, PermissionEnum.UPDATE_STUDENT_FILIERE], _or=True)
def change_student_filiere_status(
    student_filiere_id: int,
    student_filiere: student_filiere_schemas.StudentFiliereStatusInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),
):
    """
    Modifier le statut d'une demande d'inscription à une filière.

    Cet endpoint permet aux administrateurs de changer le statut d'une demande
    (validation, rejet, etc.). Nécessite UPDATE_STUDENT_FILIERE_SA ou UPDATE_STUDENT_FILIERE.

    Args:
        student_filiere_id (int): 
            ID de la demande à modifier (>0)
        student_filiere (StudentFiliereStatusInput): 
            Objet contenant:
            - status (str): Nouveau statut (validated/rejected/pending)
            - comment (Optional[str]): Commentaire sur le changement
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        StudentFiliere: 
            Demande mise à jour avec:
            - Nouveau statut
            - Date de modification
            - Validateur (current_user)
            - Commentaire éventuel

    Raises:
        HTTPException:
            - 400: Statut invalide
            - 403: Permissions insuffisantes
            - 404: Demande non trouvée
            - 422: Erreur de validation
            - 500: Erreur serveur interne
    """
    return student_filiere_service.change_student_filiere_status(
        db=db, student_filiere_id=student_filiere_id, student_filiere=student_filiere, current_user=current_user
    )

#student  
@router.get(
    "/confirmed_choice/{student_filiere_id}",
    response_model=student_filiere_schemas.StudentFiliere,
)
def confirmed_choice_student_filiere(
    student_filiere_id: int, db: Session = Depends(get_db)
):
    """
    Confirmer le choix final d'une filière par un étudiant.

    Cet endpoint permet à un étudiant de marquer une demande d'inscription
    comme étant son choix définitif de filière.

    Args:
        student_filiere_id (int): 
            ID de la demande d'inscription (>0)
            (doit appartenir à l'étudiant et être validée)
        db (Session): 
            Session de base de données SQLAlchemy

    Returns:
        StudentFiliere: 
            Demande mise à jour avec:
            - status: "confirmed"
            - confirmed_at: Date de confirmation
            - Autres détails de la demande

    Raises:
        HTTPException:
            - 400: Demande non valide pour confirmation
            - 403: La demande n'appartient pas à l'étudiant
            - 404: Demande non trouvée
            - 500: Erreur serveur interne
    """
    return student_filiere_service.confirmed_choice_student_filiere(
        db=db, student_filiere_id=student_filiere_id
    )

#school
@router.put(
    "/validation_student_final_choice/{student_filiere_id}",
    response_model=student_filiere_schemas.StudentFiliere,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_FILIERE_SA])
def validation_student_final_choice(
    student_filiere_id: int,
    student_filiere: student_filiere_schemas.StudentFiliereStatusInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),  # Inject the current user
):
    """
    Valider le choix définitif d'une filière par un étudiant (admin école).

    Cet endpoint permet à un administrateur d'école de valider officiellement
    le choix définitif d'une filière par un étudiant. Nécessite UPDATE_STUDENT_FILIERE_SA.

    Args:
        student_filiere_id (int): 
            ID de la demande d'inscription (>0)
        student_filiere (StudentFiliereStatusInput): 
            Objet contenant:
            - status (str): Doit être "validated"
            - comment (Optional[str]): Commentaire de validation
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        StudentFiliere: 
            Demande mise à jour avec:
            - status: "validated"
            - validated_by: ID de l'administrateur
            - validated_at: Date de validation
            - comment: Commentaire éventuel

    Raises:
        HTTPException:
            - 400: Statut invalide ou demande non confirmée
            - 403: Permissions insuffisantes
            - 404: Demande non trouvée
            - 422: Erreur de validation
            - 500: Erreur serveur interne
    """
    return student_filiere_service.validation_student_final_choice(
        db=db, student_filiere_id=student_filiere_id, student_filiere=student_filiere
    )
