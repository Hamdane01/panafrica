from sqlalchemy.orm import Session
from sqlalchemy import asc, desc, and_, cast, String
from sqlalchemy.sql import func
from fastapi import HTTPException, Request
from app.schemas.v1 import payment as payment_schemas
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.utils.helpers import generate_receipt_number  # Import the helper function
from app.models.v1.payment import PaymentMethod, PaymentStatus, OnlineProvider, Payment as PaymentModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.city import City as CityModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.filiere_school_site_session import (
    FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel,
)
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.fee import Fee as FeeModel, Category
from app.models.v1.student_filiere import Etat
import stripe
import paypalrestsdk
import os


# Initialize Stripe and PayPal with keys from environment variables
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
# stripe_webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")

# paypalrestsdk.configure({
#     "mode": "sandbox",  # or "live" for production environment
#     "client_id": os.getenv("PAYPAL_CLIENT_ID"),
#     "client_secret": os.getenv("PAYPAL_CLIENT_SECRET")
# })


def create_payment(
    db: Session,
    payment_request: payment_schemas.PaymentInput,
    current_user: user_schemas.User,
):

    try:
        # Retrieve session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="Session settings not found")

        # Retrieve or validate fee
        fee = None
        if payment_request.fee_id:
            fee = db.query(FeeModel).filter_by(id=payment_request.fee_id).first()
            if not fee:
                raise HTTPException(status_code=404, detail="Fee not found")
        else:
            registration_fee = (
                db.query(FeeModel)
                .filter_by(
                    category=Category.registration, session_id=setting.session_id
                )
                .first()
            )
            if not registration_fee:
                raise HTTPException(
                    status_code=404, detail="Registration fee not found in this session"
                )
            payment_request.fee_id = registration_fee.id
            fee = registration_fee

        # Check for total paid amount and fee balance
        total_paid_amount = (
            db.query(func.coalesce(func.sum(PaymentModel.amount), 0.0))
            .filter(
                PaymentModel.student_id == payment_request.student_id,
                PaymentModel.fee_id == payment_request.fee_id,
                PaymentModel.status ==PaymentStatus.succeeded
            )
            .scalar()
        )

        # Check if payment exceeds fee or is already completed
        if total_paid_amount >= fee.amount:
            raise HTTPException(
                status_code=400, detail="Payment for this fee is already completed"
            )
        if payment_request.amount + total_paid_amount > fee.amount:
            raise HTTPException(status_code=400, detail="Amount exceeds fee balance")

        # Set payment status based on remaining balance
        status = (
            PaymentStatus.succeeded
            if payment_request.amount + total_paid_amount >= fee.amount
            else PaymentStatus.pending
        )
        receipt_number = generate_receipt_number()  # Unique receipt number

        # Handle online payments
        # if payment_request.payment_method == PaymentMethod.online:
        #     # if payment_request.provider == OnlineProvider.stripe:

        #     # Stripe payment intent creation
        #     payment_intent = stripe.PaymentIntent.create(
        #         amount=int(payment_request.amount * 100),  # Amount in cents for Stripe
        #         currency=payment_request.currency,
        #         description=payment_request.description
        #     )
        #     payment_request.reference_number = payment_intent["id"]
        #     status = PaymentStatus.pending  # Pending until confirmed

        # elif payment_request.provider == OnlineProvider.paypal:
        #     # PayPal payment creation
        #     payment = paypalrestsdk.Payment({
        #         "intent": "sale",
        #         "payer": {"payment_method": "paypal"},
        #         "transactions": [{
        #             "amount": {
        #                 "total": f"{payment_request.amount:.2f}",
        #                 "currency": payment_request.currency
        #             },
        #             "description": payment_request.description
        #         }],
        #         "redirect_urls": {
        #             "return_url": "http://localhost:3000/success",
        #             "cancel_url": "http://localhost:3000/cancel"
        #         }
        #     })
        #     if payment.create():
        #         payment_request.reference_number = payment.id
        #         status = PaymentStatus.pending
        #     else:
        #         raise HTTPException(status_code=400, detail="PayPal error: Payment not created")
        # else:
        #     raise HTTPException(status_code=400, detail="Invalid online payment provider")

        # Create and save payment record
        db_payment = PaymentModel(
            **payment_request.dict(),
            created_by_id=current_user.id,
            receipt_number=receipt_number,
            status=PaymentStatus.succeeded,
        )
        db.add(db_payment)
        db.commit()
        db.refresh(db_payment)

        return db_payment
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction and raise HTTPException with error details
        db.rollback()
        raise HTTPException(
            status_code=400, detail=f"Payment creation failed: {str(e)}"
        )


def create_payment_session(
    db: Session,
    payment_request: payment_schemas.OnlinePaymentInput,
    current_student: student_schemas.Student,
):
    try:

        # Retrieve session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="Session settings not found")

        # Retrieve or validate fee
        fee = None
        if payment_request.fee_id:
            fee = db.query(FeeModel).filter_by(id=payment_request.fee_id).first()
            if not fee:
                raise HTTPException(status_code=404, detail="Fee not found")
        else:
            registration_fee = (
                db.query(FeeModel)
                .filter_by(
                    category=Category.registration, session_id=setting.session_id
                )
                .first()
            )
            if not registration_fee:
                raise HTTPException(
                    status_code=404, detail="Registration fee not found in this session"
                )
            payment_request.fee_id = registration_fee.id
            fee = registration_fee

        # # Check for total paid amount and fee balance
        # total_paid_amount = (
        #     db.query(func.coalesce(func.sum(PaymentModel.amount), 0.0))
        #     .filter(
        #         PaymentModel.student_id == current_student.id,
        #         PaymentModel.fee_id == payment_request.fee_id,
        #     )
        #     .scalar()
        # )

        # # Check if payment exceeds fee or is already completed
        # if total_paid_amount >= fee.amount:
        #     raise HTTPException(
        #         status_code=400, detail="Payment for this fee is already completed"
        #     )
        # if fee.amount + total_paid_amount > fee.amount:
        #     raise HTTPException(status_code=400, detail="Amount exceeds fee balance")

        # Create payment session in Stripe
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": payment_request.currency,
                        "product_data": {
                            "name": fee.name,
                        },
                        "unit_amount": int(fee.amount) * 100,
                    },
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url=payment_request.success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=payment_request.cancel_url,
            client_reference_id=current_student.id,  # Optionally pass the student id for future reference
            metadata={
                "fee_id": payment_request.fee_id
            },  # Store additional data in metadata
        )

        payment = (
            db.query(PaymentModel)
            .filter(
                PaymentModel.student_id == current_student.id,
                PaymentModel.fee_id == payment_request.fee_id,
            )
            .first()
        )

        receipt_number = generate_receipt_number()  # Unique receipt number

        if payment:
            payment.amount = fee.amount
            payment.currency = payment_request.currency
            payment.payment_method = PaymentMethod.online
            payment.provider = OnlineProvider.stripe
            payment.description = ""
            payment.status = PaymentStatus.pending
            payment.receipt_number = receipt_number
            payment.session_id = session.id
        else:

            # Save initial payment record in database
            payment = PaymentModel(
                student_id=current_student.id,
                fee_id=payment_request.fee_id,
                amount=fee.amount,
                currency=payment_request.currency,
                payment_method=PaymentMethod.online,
                provider = OnlineProvider.stripe,
                description="",
                status=PaymentStatus.pending,
                receipt_number=receipt_number,
                session_id=session.id,
            )
            db.add(payment)
            
        db.commit()
        db.refresh(payment)

        return {"sessionId": session.id}

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def verify_payment(db: Session, session_id: str):
    try:
        
        if not session_id:
            raise ValueError("session_id is missing or invalid")
       
        session = stripe.checkout.Session.retrieve(session_id)
        
        if not session.payment_intent:
            raise ValueError("PaymentIntent ID is missing from the session")
        
        payment_intent = stripe.PaymentIntent.retrieve(session.payment_intent)
        
        

        if payment_intent.status == "succeeded":
            # Update payment record in the database
            payment = db.query(PaymentModel).filter_by(session_id=session_id).first()
            if payment:
                payment.status = PaymentStatus.succeeded
                db.commit()
            return {"status": "Succeeded"}
        else:
             # Update payment record in the database
            payment = db.query(PaymentModel).filter_by(session_id=session_id).first()
            if payment:
                payment.status = PaymentStatus.failed
                db.commit()
            return {"status": payment_intent.status}
    except HTTPException as e:
        raise e  
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# async def stripe_webhook(db: Session, request: Request):
#     """
#     Stripe webhook handler that verifies and processes payment events from Stripe.

#     Parameters:
#     - db (Session): SQLAlchemy session for database interaction.
#     - request (Request): FastAPI Request object containing the webhook payload.

#     Process:
#     1. Reads the payload from the request body and retrieves Stripe signature header.
#     2. Verifies the event signature with Stripe to confirm authenticity.
#     3. Based on the event type:
#         - For `payment_intent.completed`: Updates payment status to 'completed' in the database.
#         - For `payment_intent.payment_failed`: Updates payment status to 'failed' in the database.

#     Returns:
#     - dict: A success message indicating successful handling.

#     Raises:
#     - HTTPException: If payload verification fails or signature is invalid.
#     """
#     payload = await request.body()
#     sig_header = request.headers.get("Stripe-Signature")
#     endpoint_secret = "your-stripe-webhook-secret"

#     try:
#         # Verify the webhook signature to ensure it came from Stripe
#         event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret)

#         # Handle the event
#         if event["type"] == "checkout.session.completed":
#             session = event["data"]["object"]  # Contains a stripe.checkout.Session

#             # Retrieve payment info from session
#             payment_intent = session["payment_intent"]
#             payment = db.query(PaymentModel).filter_by(receipt_number=session["id"]).first()

#             # If the payment record is not found, raise an error
#             if not payment:
#                 raise HTTPException(status_code=404, detail="Payment not found in database")

#             # Mark the payment as successful
#             payment.status = PaymentStatus.succeeded
#             payment.stripe_payment_intent = payment_intent  # Optionally store Stripe payment intent
#             db.commit()

#             # Optionally perform any other post-payment actions here, e.g., sending a confirmation email

#         return {"status": "success"}

#     except stripe.error.SignatureVerificationError as e:
#         raise HTTPException(status_code=400, detail="Invalid signature")
#     except Exception as e:
#         raise HTTPException(status_code=400, detail="Webhook Error: {}".format(str(e)))

# async def paypal_webhook(db: Session, request: Request):
#     """
#     PayPal webhook handler to process PayPal payment events.

#     Parameters:
#     - db (Session): SQLAlchemy session for database interaction.
#     - request (Request): FastAPI Request object containing the webhook payload.

#     Process:
#     1. Extracts the JSON payload from the request.
#     2. Processes the event type from PayPal:
#         - For `PAYMENT.SALE.COMPLETED`: Updates payment status to 'completed'.
#         - For `PAYMENT.SALE.DENIED`: Updates payment status to 'failed'.

#     Returns:
#     - dict: Success message indicating event processing completion.

#     Raises:
#     - HTTPException: If event type or data structure is unexpected.
#     """
#     payload = await request.json()

#     event_type = payload.get("event_type")
#     resource = payload.get("resource")
#     transaction_id = resource.get("id")

#     # Process PayPal events based on the type
#     if event_type == "PAYMENT.SALE.COMPLETED":
#         db_payment = db.query(PaymentModel).filter(PaymentModel.reference_number == transaction_id).first()
#         if db_payment:
#             db_payment.status = PaymentStatus.completed
#             db.commit()
#     elif event_type == "PAYMENT.SALE.DENIED":
#         db_payment = db.query(PaymentModel).filter(PaymentModel.reference_number == transaction_id).first()
#         if db_payment:
#             db_payment.status = PaymentStatus.failed
#             db.commit()

#     return {"status": "success"}


def get_payments(db: Session, skip: int, limit: int):
    """
    Retrieves a list of payments from the database, excluding canceled payments.

    Parameters:
    - db (Session): The database session to execute queries.
    - skip (int): The number of records to skip (used for pagination).
    - limit (int): The maximum number of records to retrieve (used for pagination).

    Returns:
    - List of PaymentModel: A list of payments excluding those with a canceled status.
    """
    try:
        query = db.query(PaymentModel)

        # Apply pagination if skip and limit values are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        # Exclude canceled payments
        payments = query.filter(PaymentModel.status != PaymentStatus.cancelled).all()

        return payments
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_student_payments(
    db: Session, skip: int, limit: int, current_student: student_schemas.Student
):

    try:
        query = db.query(PaymentModel)

        # Apply pagination if skip and limit values are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        # Exclude canceled payments
        payments = query.filter(
            PaymentModel.status != PaymentStatus.cancelled,
            PaymentModel.student_id == current_student.id,
        ).all()

        return payments
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def search_payments(
    db: Session,
    search_payment: payment_schemas.SearchPaymentsInput,
    skip: int,
    limit: int,
):

    try:
        # Retrieve the session setting, required for filtering by current session.
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Initialize the base query for PaymentModel, joining related models to enable filtering on associated fields.
        query = (
            db.query(PaymentModel)
            # .join(StudentSessionModel)
            .join(FeeModel)
            .join(StudentModel)
            .outerjoin(StudentModel.nationality)
            .filter(
                # Apply general search across student and payment fields for flexible matching.
                (StudentModel.first_name.ilike(f"%{search_payment.search}%"))
                | (StudentModel.last_name.ilike(f"%{search_payment.search}%"))
                | (StudentModel.email.ilike(f"%{search_payment.search}%"))
                | (StudentModel.phone.ilike(f"%{search_payment.search}%"))
                | (StudentModel.birth_place.ilike(f"%{search_payment.search}%"))
                | (StudentModel.identity_number.ilike(f"%{search_payment.search}%"))
                | (StudentModel.postal_code.ilike(f"%{search_payment.search}%"))
                | (StudentModel.address.ilike(f"%{search_payment.search}%"))
                | (
                    cast(PaymentModel.amount, String).ilike(
                        f"%{search_payment.search}%"
                    )
                )
                | (PaymentModel.reference_number.ilike(f"%{search_payment.search}%"))
                | (PaymentModel.cheque_number.ilike(f"%{search_payment.search}%"))
                | (PaymentModel.bank_name.ilike(f"%{search_payment.search}%"))
                | (PaymentModel.receipt_number.ilike(f"%{search_payment.search}%"))
            )
            # Additional joins for filters on related models.
            .outerjoin(
                StudentFiliereModel, StudentFiliereModel.student_id == StudentModel.id
            )
            .outerjoin(
                FiliereSchoolSiteSessionModel,
                StudentFiliereModel.filiere_school_site_session_id
                == FiliereSchoolSiteSessionModel.id,
            )
            .outerjoin(FiliereSchoolSiteSessionModel.school_site)
            .outerjoin(FiliereSchoolSiteSessionModel.filiere)
            .outerjoin(FiliereModel.training_level)
            .outerjoin(FiliereModel.domain)
            .outerjoin(CountryModel, CountryModel.id == NationalityModel.country_id)
            .outerjoin(CityModel, CityModel.id == StudentModel.city_id)
        )

        # Apply payments for specific fields if provided
        if search_payment.student_id:
            query = query.filter(StudentModel.id == search_payment.student_id)
        if search_payment.gender:
            query = query.filter(StudentModel.gender == search_payment.gender)
        if search_payment.country_id:
            query = query.filter(
                NationalityModel.country_id == search_payment.country_id
            )
        if search_payment.nationality_id:
            query = query.filter(
                StudentModel.nationality_id == search_payment.nationality_id
            )
        if search_payment.city_id:
            query = query.filter(StudentModel.city_id == search_payment.city_id)
        if search_payment.school_site_id:
            query = query.filter(SchoolSiteModel.id == search_payment.school_site_id)
        if search_payment.filiere_id:
            query = query.filter(
                FiliereSchoolSiteSessionModel.filiere_id == search_payment.filiere_id
            )
        if search_payment.domain_id:
            query = query.filter(FiliereModel.domain_id == search_payment.domain_id)
        if search_payment.training_level_id:
            query = query.filter(
                FiliereModel.training_level_id == search_payment.training_level_id
            )
        if search_payment.fee_id:
            query = query.filter(PaymentModel.fee_id == search_payment.fee_id)
        if search_payment.category:
            query = query.filter(FeeModel.category == search_payment.category)
        if search_payment.applicable_to:
            query = query.filter(FeeModel.applicable_to == search_payment.applicable_to)
        if search_payment.payment_method:
            query = query.filter(
                PaymentModel.payment_method == search_payment.payment_method
            )
        if search_payment.provider:
            query = query.filter(PaymentModel.provider == search_payment.provider)
        if search_payment.status:
            query = query.filter(PaymentModel.status == search_payment.status)
        if search_payment.start_date:
            query = query.filter(PaymentModel.date >= search_payment.start_date)
        if search_payment.end_date:
            query = query.filter(PaymentModel.date <= search_payment.end_date)

        # Filter by session using the setting's session_id.
        query = query.filter(FeeModel.session_id == setting.session_id)

        # Sorting logic based on the provided sort_by attribute.
        if search_payment.sort_by == "student":
            column = getattr(StudentModel, "first_name", None)
        elif search_payment.sort_by == "gender":
            column = getattr(StudentModel, "gender", None)
        elif search_payment.sort_by == "country":
            column = getattr(CountryModel, "name", None)
        elif search_payment.sort_by == "nationality":
            column = getattr(NationalityModel, "name", None)
        elif search_payment.sort_by == "city":
            column = getattr(CityModel, "name", None)
        elif search_payment.sort_by == "school_site":
            column = getattr(SchoolSiteModel, "name", None)
        elif search_payment.sort_by == "filiere":
            column = getattr(FiliereModel, "name", None)
        elif search_payment.sort_by == "domain":
            column = getattr(DomainModel, "name", None)
        elif search_payment.sort_by == "training_level":
            column = getattr(TrainingLevelModel, "order", None)
        elif search_payment.sort_by == "fee":
            column = getattr(FeeModel, "name", None)
        elif search_payment.sort_by == "applicable_to":
            column = getattr(FeeModel, "applicable_to", None)
        elif search_payment.sort_by == "category":
            column = getattr(FeeModel, "category", None)
        elif search_payment.sort_by == "payment_method":
            column = getattr(PaymentModel, "payment_method", None)
        elif search_payment.sort_by == "provider":
            column = getattr(PaymentModel, "provider", None)
        elif search_payment.sort_by == "status":
            column = getattr(PaymentModel, "status", None)
        elif search_payment.sort_by == "date":
            column = getattr(PaymentModel, "date", None)

        # Apply sorting direction
        if search_payment.order == "asc":
            query = query.order_by(asc(column))
        elif search_payment.order == "desc":
            query = query.order_by(desc(column))

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        # Execute the query with pagination
        payments = query.all()

        return payments
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_payment(db: Session, payment_id: int):
    """
    Retrieves a payment record by its ID from the database.

    Args:
        db (Session): The database session for executing queries.
        payment_id (int): The ID of the payment to retrieve.

    Returns:
        PaymentModel: The payment record if found.

    Raises:
        HTTPException: Raised with status 404 if payment is not found, or 400 in case of other errors.
    """
    try:
        # Query the database for a payment record by its ID
        payment = db.query(PaymentModel).filter(PaymentModel.id == payment_id).first()

        # If no payment is found, raise a 404 error
        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found")

        return payment
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback any transaction in case of an error and raise an HTTP exception
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def cancel_payment(db: Session, payment_id: int,cancel_payment:payment_schemas.cancelPaymentInput,current_user: user_schemas.User,):
    """
    Cancels a payment by updating its status to 'cancelled'.

    Args:
        db (Session): The database session for executing queries.
        payment_id (int): The ID of the payment to cancel.

    Returns:
        PaymentModel: The updated payment record with status set to 'cancelled'.

    Raises:
        HTTPException: Raised with status 404 if payment is not found, or 400 in case of other errors.
    """
    try:
        # Query the database for a payment record by its ID
        payment = db.query(PaymentModel).filter(PaymentModel.id == payment_id).first()

        # If no payment is found, raise a 404 error
        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found")

        # Update the payment status to 'cancelled' and commit the changes
        payment.status = PaymentStatus.cancelled
        payment.cancelled_reason = cancel_payment.cancelled_reason
        payment.cancelled_by_id=current_user.id
        db.commit()

        # Refresh the payment instance to reflect the updated data from the database
        db.refresh(payment)

        return payment  
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback any transaction in case of an error and raise an HTTP exception
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
def stripe_webhook(db: Session, request: Request):
    
    return False
    
def paypal_webhook(db: Session, request: Request):
    
    return False