from fastapi import APIRouter, Depends, HTTPException, Request, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import payment_service
from app.utils.database import get_db
from app.schemas.v1 import payment as payment_schemas
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.auth import get_current_user, get_current_student
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/payments")


@router.post("/", response_model=payment_schemas.Payment)
@require_permissions([PermissionEnum.CREATE_PAYMENT])
def create_new_payment(
    payment: payment_schemas.PaymentInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouvel enregistrement de paiement.

    Cet endpoint permet d'enregistrer un paiement dans le système.
    Nécessite la permission CREATE_PAYMENT.

    Args:
        payment (PaymentInput): Contient:
            - amount: Montant du paiement
            - payment_method: Méthode de paiement (espèces, virement, etc.)
            - reference_number: Référence unique
            - student_id: ID de l'étudiant concerné
            - payment_date: Date du paiement
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant l'opération.

    Returns:
        Payment: Objet Payment créé avec tous les détails.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'étudiant n'existe pas
    """
    return payment_service.create_payment(db=db, payment_request=payment, current_user=current_user)


@router.post("/create-checkout-session", summary="Create Stripe Checkout Session")
async def create_checkout_session(
    payment_request: payment_schemas.OnlinePaymentInput, 
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Crée une session de paiement Stripe pour un paiement en ligne.

    Cet endpoint initialise un paiement via Stripe Checkout.
    Le processus est asynchrone et géré en arrière-plan.

    Args:
        payment_request (OnlinePaymentInput): Contient:
            - amount: Montant à payer
            - currency: Devise (ex: 'EUR', 'XOF')
            - description: Description du paiement
            - metadata: Métadonnées supplémentaires
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié effectuant le paiement.
        background_tasks (BackgroundTasks): Pour le traitement asynchrone.

    Returns:
        dict: Contient l'ID de session Stripe au format {'sessionId': 'cs_test_...'}.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 500 en cas d'erreur Stripe
    """
    return payment_service.create_payment_session(db=db, payment_request=payment_request, current_student=current_student)


@router.get("/verify")
async def verify_payment(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Vérifie le statut d'une session de paiement Stripe.

    Cet endpoint interroge Stripe pour obtenir le statut actuel d'un paiement
    via son ID de session.

    Args:
        session_id (str): ID unique de la session Stripe.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        dict: Résultat de la vérification contenant:
            - status: Statut du paiement ('complete', 'open', 'expired')
            - payment_intent: Détails du paiement
            - metadata: Métadonnées associées

    Raises:
        HTTPException:
            - 400 si l'ID de session est invalide
            - 404 si la session n'existe pas
            - 500 en cas d'erreur Stripe
    """
    return payment_service.verify_payment(db=db, session_id=session_id)


@router.post("/webhook")
@disable_route()
async def stripe_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Traite les webhooks Stripe pour les mises à jour de paiement.

    Cet endpoint reçoit et traite les événements Stripe (paiement réussi, échoué, etc.).
    La route est désactivée par défaut (@disable_route) et nécessite une activation explicite.

    Args:
        request (Request): Payload du webhook Stripe.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        dict: Réponse JSON confirmant la réception de l'événement.

    Raises:
        HTTPException:
            - 400 si le payload est invalide
            - 401 si la signature est invalide
            - 503 si la route est désactivée
    """
    return payment_service.stripe_webhook(db=db, request=request)


@router.post("/webhook/paypal")
@disable_route()
async def paypal_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Traite les webhooks PayPal pour les mises à jour de paiement.

    Cet endpoint reçoit et traite les événements PayPal (paiement réussi, échoué, etc.).
    La route est désactivée par défaut (@disable_route) et nécessite une activation explicite.

    Args:
        request (Request): Payload du webhook PayPal.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        dict: Réponse JSON confirmant la réception de l'événement.

    Raises:
        HTTPException:
            - 400 si le payload est invalide
            - 401 si la signature est invalide
            - 503 si la route est désactivée
    """
    return payment_service.paypal_webhook(db=db, request=request)


@router.get("/", response_model=List[payment_schemas.Payment])
@require_permissions([PermissionEnum.READ_PAYMENT])
def read_payments(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la liste des paiements enregistrés.

    Cet endpoint permet de lister les paiements avec pagination.
    Nécessite la permission READ_PAYMENT.

    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[Payment]: Liste des paiements avec leurs détails complets.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return payment_service.get_payments(db=db, skip=skip, limit=limit)


@router.get(
    "/student", 
    response_model=List[payment_schemas.Payment], 
    summary="Retrieve Student Payments",
    description="Fetches the list of payments made by the currently authenticated student. Supports pagination using `skip` and `limit` query parameters."
)
def read_student_payments(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupère les paiements d'un étudiant spécifique.

    Cet endpoint permet à un étudiant authentifié de consulter l'historique de ses propres paiements.
    Supporte la pagination via les paramètres skip et limit.

    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié dont on veut les paiements.

    Returns:
        List[Payment]: Liste des paiements de l'étudiant avec détails complets.

    Raises:
        HTTPException:
            - 401 si non authentifié
    """
    payments = payment_service.get_student_payments(
        db=db, 
        skip=skip, 
        limit=limit, 
        current_student=current_student
    )
    return payments


@router.post("/search", response_model=List[payment_schemas.Payment])
@require_permissions([PermissionEnum.READ_PAYMENT])
def search_payments(
    search_payment: payment_schemas.SearchPaymentsInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Effectue une recherche avancée de paiements.

    Permet de filtrer les paiements selon divers critères (méthode, statut, période, etc.).
    Nécessite la permission READ_PAYMENT.

    Args:
        search_payment (SearchPaymentsInput): Contient:
            - payment_method: Méthode de paiement
            - status: Statut du paiement
            - start_date: Date de début
            - end_date: Date de fin
            - student_id: ID de l'étudiant
        skip (int, optional): Offset pour pagination.
        limit (int, optional): Limite de résultats.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la recherche.

    Returns:
        List[Payment]: Paiements correspondant aux critères.

    Raises:
        HTTPException:
            - 400 si les filtres sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    payments = payment_service.search_payments(db=db, search_payment=search_payment, skip=skip, limit=limit)
    return payments

#student && admin
@router.get("/{payment_id}", response_model=payment_schemas.Payment)
def read_payment(
    payment_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère les détails d'un paiement spécifique.

    Cet endpoint permet de consulter un paiement particulier par son ID.
    Accessible par l'étudiant concerné ou un administrateur.

    Args:
        payment_id (int): ID unique du paiement à consulter.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        Payment: Détails complets du paiement demandé.

    Raises:
        HTTPException:
            - 404 si le paiement n'existe pas
            - 403 si l'utilisateur n'a pas accès à ce paiement
    """
    return payment_service.get_payment(db=db, payment_id=payment_id)


@router.put("/{payment_id}", response_model=payment_schemas.Payment)
@require_permissions([PermissionEnum.CANCEL_PAYMENT])
def cancel_payment(
    payment_id: int,
    cancel_payment: payment_schemas.cancelPaymentInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Annule un paiement existant.

    Permet de marquer un paiement comme annulé avec une raison.
    Nécessite la permission CANCEL_PAYMENT.

    Args:
        payment_id (int): ID du paiement à annuler.
        cancel_payment (cancelPaymentInput): Contient:
            - reason: Raison de l'annulation
            - comment: Commentaire optionnel
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant l'opération.

    Returns:
        Payment: Paiement mis à jour avec statut 'cancelled'.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le paiement n'existe pas
            - 409 si le paiement est déjà annulé
    """
    return payment_service.cancel_payment(db=db, payment_id=payment_id, cancel_payment=cancel_payment, current_user=current_user)
