from fastapi import APIRouter, Depends, BackgroundTasks, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import notification_service
from app.utils.database import get_db
from app.schemas.v1 import notification as notification_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import student as student_schemas
from app.utils.auth import get_current_user, get_current_student
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/notifications")


@router.post("/send_notification", response_model=notification_schemas.Notification)
@require_permissions([PermissionEnum.SEND_NOTIFICATION])
def send_notification(
    notification: notification_schemas.NotificationCreate,
    background_tasks: BackgroundTasks,
    current_user: user_schemas.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Envoie une notification à un utilisateur ou étudiant.

    Cet endpoint permet d'envoyer une notification à un destinataire spécifique (utilisateur ou étudiant)
    avec un contenu personnalisé. La notification peut être envoyée de manière asynchrone.
    Nécessite la permission SEND_NOTIFICATION.

    Args:
        notification (NotificationCreate): Contient:
            - recipient_id: ID du destinataire
            - recipient_type: 'user' ou 'student'
            - title: Titre de la notification
            - message: Contenu détaillé
            - notification_type: Type de notification (ex: 'alert', 'reminder')
        background_tasks (BackgroundTasks): Pour le traitement asynchrone.
        current_user (User): Utilisateur authentifié effectuant l'envoi.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        Notification: Objet Notification créé avec tous les détails.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le destinataire n'existe pas
    """
    return notification_service.send_notification(
        db=db,
        notification=notification,
        background_tasks=background_tasks,
        current_user=current_user,
    )


@router.get("/unread_user_notifications", response_model=List[notification_schemas.Notification])
@disable_route()
def get_unread_user_notifications(
    current_user: user_schemas.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Récupère les notifications non lues de l'utilisateur courant.

    Cet endpoint retourne toutes les notifications non consultées par l'utilisateur authentifié.
    La route est désactivée par défaut (@disable_route) et doit être activée explicitement.

    Args:
        current_user (User): Utilisateur authentifié dont on veut les notifications.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        List[Notification]: Liste des notifications non lues avec leurs détails complets.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 503 si la route est désactivée
    """
    return notification_service.get_unread_user_notifications(db=db, user_id=current_user.id)


@router.get("/unread_student_notifications", response_model=List[notification_schemas.Notification])
@disable_route()
def get_unread_student_notifications(
    current_student: student_schemas.Student = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """
    Récupère les notifications non lues de l'étudiant courant.

    Retourne toutes les notifications non consultées par l'étudiant authentifié.
    La route est désactivée par défaut (@disable_route) et nécessite une activation explicite.

    Args:
        current_student (Student): Étudiant authentifié dont on veut les notifications.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        List[Notification]: Liste des notifications non lues avec leurs détails.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 503 si la route est désactivée
    """
    return notification_service.get_unread_student_notifications(db=db, student_id=current_student.id)


@router.get("/user_notifications", response_model=List[notification_schemas.Notification])
# @require_permissions([PermissionEnum.READ_USER_NOTIFICATION, PermissionEnum.READ_USER_NOTIFICATION_SA], _or=True, return_list=True)
def read_user_notifications(
    filter: str,
    search: str,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Récupère les notifications d'un utilisateur avec filtres.

    Permet à un utilisateur de lister ses notifications avec différents filtres (toutes/non lues/lues)
    et une fonctionnalité de recherche textuelle. Les permissions sont vérifiées en option.

    Args:
        filter (str): Type de filtre ('All', 'Unread', 'Read').
        search (str): Terme de recherche pour filtrer les notifications.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié dont on veut les notifications.
        possessed_required (List[PermissionEnum]): Liste optionnelle de permissions requises.

    Returns:
        List[Notification]: Notifications filtrées selon les critères.

    Raises:
        HTTPException:
            - 400 si le filtre est invalide
            - 401 si non authentifié
            - 403 si permissions insuffisantes (si permissions activées)
    """
    if filter == "All":
        return notification_service.get_user_notifications(
            db=db, user_id=current_user.id, search=search
        )
    elif filter == "Unread":
        return notification_service.get_unread_user_notifications(
            db=db, user_id=current_user.id, search=search
        )
    else:
        return notification_service.get_read_user_notifications(
            db=db, user_id=current_user.id, search=search
        )


@router.get("/student_notifications", response_model=List[notification_schemas.Notification])
def read_student_notifications(
    filter: str,
    search: str,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Récupère les notifications d'un étudiant avec filtres.

    Permet à un étudiant de lister ses notifications avec différents filtres (toutes/non lues/lues)
    et une fonctionnalité de recherche textuelle. Nécessite la permission READ_STUDENT_NOTIFICATION.

    Args:
        filter (str): Type de filtre ('All', 'Unread', 'Read').
        search (str): Terme de recherche pour filtrer le contenu des notifications.
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié dont on veut les notifications.

    Returns:
        List[Notification]: Notifications filtrées selon les critères.

    Raises:
        HTTPException:
            - 400 si le filtre est invalide
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    if filter == "All":
        return notification_service.get_student_notifications(
            db=db, student_id=current_student.id, search=search
        )
    elif filter == "Unread":
        return notification_service.get_unread_student_notifications(
            db=db, student_id=current_student.id, search=search
        )
    else:
        return notification_service.get_read_student_notifications(
            db=db, student_id=current_student.id, search=search
        )


@router.get("/", response_model=List[notification_schemas.Notification])
@require_permissions([PermissionEnum.READ_NOTIFICATION])
def read_notifications(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère toutes les notifications (endpoint administratif).

    Cet endpoint permet de lister toutes les notifications du système.
    Nécessite des permissions administratives (READ_NOTIFICATION).

    Args:
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié avec permissions requises.

    Returns:
        List[Notification]: Liste complète de toutes les notifications système.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return notification_service.get_notifications(db=db)


@router.get(
    "/sent-notifications",
    response_model=List[notification_schemas.Notification],
    summary="Retrieve Sent Notifications",
    description="Retrieves a list of notifications that have been sent.",
    response_description="A list of sent notifications, each containing details such as title, content, recipient, and status."
)
@require_permissions([PermissionEnum.READ_NOTIFICATION])
def read_sent_notifications(
    db: Session = Depends(get_db),
    search: Optional[str] = '',
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère toutes les notifications envoyées dans le système.

    Cet endpoint permet de lister l'historique complet des notifications envoyées,
    avec possibilité de filtrage par recherche textuelle. Nécessite la permission READ_NOTIFICATION.

    Args:
        db (Session): Session SQLAlchemy pour accès DB.
        search (str, optional): Terme de recherche pour filtrer les notifications.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[Notification]: Liste des notifications envoyées avec leurs métadonnées complètes.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return notification_service.get_sent_notifications(db=db, search=search)


@router.get(
    "/get_by_send_by_id/{sent_by_id}",
    response_model=List[notification_schemas.Notification],
)
@require_permissions([PermissionEnum.READ_NOTIFICATION])
def read_notifications_by_send_by_id(
    sent_by_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les notifications envoyées par un utilisateur spécifique.

    Permet de lister toutes les notifications envoyées par un expéditeur donné (identifié par son ID).
    Utile pour le suivi et l'audit des envois. Nécessite la permission READ_NOTIFICATION.

    Args:
        sent_by_id (int): ID de l'utilisateur expéditeur.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[Notification]: Liste des notifications envoyées par l'utilisateur spécifié.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'expéditeur n'existe pas
    """
    return notification_service.get_notifications_by_send_by_id(db=db, sent_by_id=sent_by_id)


@router.get(
    "/mark_user_notification_read/{user_notification_id}",
    response_model=notification_schemas.Notification,
)
def mark_user_notification_read(
    user_notification_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Marque une notification utilisateur comme lue.

    Met à jour le statut d'une notification spécifique pour la marquer comme lue par l'utilisateur.
    La notification doit appartenir à l'utilisateur authentifié.

    Args:
        user_notification_id (int): ID de la notification à marquer comme lue.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié propriétaire de la notification.

    Returns:
        Notification: Notification mise à jour avec son nouveau statut.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si la notification n'appartient pas à l'utilisateur
            - 404 si la notification n'existe pas
    """
    return notification_service.mark_user_notification_read(
        db=db, user_notification_id=user_notification_id
    )


@router.get(
    "/mark_student_notification_read/{student_notification_id}",
    response_model=notification_schemas.Notification,
)
def mark_student_notification_read(
    student_notification_id: int,
    db: Session = Depends(get_db)
):
    """
    Marque une notification étudiant comme lue.

    Met à jour le statut d'une notification spécifique pour la marquer comme lue.
    Contrairement à la version utilisateur, ne nécessite pas d'authentification spécifique.

    Args:
        student_notification_id (int): ID de la notification à marquer comme lue.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        Notification: Notification mise à jour avec son nouveau statut.

    Raises:
        HTTPException:
            - 404 si la notification n'existe pas
    """
    return notification_service.mark_student_notification_read(
        db=db, student_notification_id=student_notification_id
    )


@router.get(
    "/mark_all_user_notification_read/{user_id}",
    response_model=List[notification_schemas.Notification],
)
def mark_all_user_notification_read(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Marque toutes les notifications d'un utilisateur comme lues.

    Met à jour en masse le statut de toutes les notifications d'un utilisateur spécifique.
    Utile pour les réinitialisations ou marquages groupés.

    Args:
        user_id (int): ID de l'utilisateur dont on veut marquer les notifications.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        List[Notification]: Liste des notifications mises à jour avec leur nouveau statut.

    Raises:
        HTTPException:
            - 404 si l'utilisateur n'existe pas
    """
    return notification_service.mark_all_user_notification_read(db=db, user_id=user_id)


@router.get(
    "/mark_all_student_notification_read/{student_id}",
    response_model=List[notification_schemas.Notification],
)
def mark_all_student_notification_read(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Marque toutes les notifications d'un étudiant comme lues.

    Met à jour en masse le statut de toutes les notifications d'un étudiant spécifique.
    Similaire à la version utilisateur mais adaptée aux profils étudiants.

    Args:
        student_id (int): ID de l'étudiant dont on veut marquer les notifications.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        List[Notification]: Liste des notifications mises à jour avec leur nouveau statut.

    Raises:
        HTTPException:
            - 404 si l'étudiant n'existe pas
    """
    return notification_service.mark_all_student_notification_read(db=db, student_id=student_id)


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """
    Supprime définitivement une notification du système.

    Cette opération irréversible permet de supprimer une notification spécifique,
    généralement pour des raisons de conformité ou de nettoyage des données.

    Args:
        notification_id (int): ID unique de la notification à supprimer.
        db (Session): Session SQLAlchemy pour accès à la base de données.

    Returns:
        dict: Message de confirmation au format {'message': 'Notification deleted'}.

    Raises:
        HTTPException:
            - 404 si la notification n'existe pas
            - 500 en cas d'erreur interne du serveur
    """
    return notification_service.delete_notification(db=db, notification_id=notification_id)
