from sqlalchemy.orm import Session, aliased
from sqlalchemy import asc, desc, and_, cast, String, func
from fastapi import HTTPException
from app.schemas.v1 import fee as fee_schemas
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.fee import Fee as FeeModel, Category, FeePaymentStatus
from app.models.v1.payment import Payment as PaymentModel, PaymentStatus
from app.models.v1.student import Student as StudentModel
from app.models.v1.student_session import StudentSession as StudentSessionModel


def create_fee(db: Session, fee_request: fee_schemas.FeeInput):

    try:

        # Get the session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Create and save the fee
        db_fee = FeeModel(**fee_request.dict(), session_id=setting.session_id)

        db.add(db_fee)
        db.commit()
        db.refresh(db_fee)

        return db_fee

    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_fees(db: Session, skip: int, limit: int):

    try:
        # Get the session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Retrieve fees from the database, applying pagination

        query = db.query(FeeModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        fees = query.filter(FeeModel.session_id == setting.session_id).all()

        return fees
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def search_student_fees(
    db: Session, search_fee: fee_schemas.SearchFeesInput, skip: int, limit: int
):

    try:
        # Get the session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Build the base query for searching student fees with joins to related models
        query = db.query(FeeModel).filter(
            # Apply filters for various fields like fee name, amount, etc.
            (cast(FeeModel.amount, String).ilike(f"%{search_fee.search}%"))
            | (FeeModel.name.ilike(f"%{search_fee.search}%"))
            | (FeeModel.description.ilike(f"%{search_fee.search}%"))
        )
        if search_fee.category:
            query = query.filter(FeeModel.category == search_fee.category)
        if search_fee.applicable_to:
            query = query.filter(FeeModel.applicable_to == search_fee.applicable_to)

        # Ensure the query is filtered by the current session
        query = query.filter(FeeModel.session_id == setting.session_id)

        # Sorting logic based on the column specified

        if search_fee.sort_by == "name":
            column = getattr(FeeModel, "name", None)
        elif search_fee.sort_by == "applicable_to":
            column = getattr(FeeModel, "applicable_to", None)
        elif search_fee.sort_by == "category":
            column = getattr(FeeModel, "category", None)

        # Apply sorting direction
        if search_fee.order == "asc":
            query = query.order_by(asc(column))
        elif search_fee.order == "desc":
            query = query.order_by(desc(column))

        # Execute the query with pagination
        fees = query.all()  # Group by Fee and Student

        students = (
            db.query(StudentModel)
            .join(
                StudentSessionModel,
                and_(
                    StudentModel.id == StudentSessionModel.student_id,
                    StudentSessionModel.session_id == setting.session_id,
                ),
            )
            
            .all()
        )

        result = []
        for fee in fees:
            for student in students:
                
                total_paid = (
                    db.query(func.coalesce(func.sum(PaymentModel.amount), 0))
                    .filter(
                        and_(
                            PaymentModel.student_id == student.id,
                            PaymentModel.fee_id == fee.id,
                            PaymentModel.status == PaymentStatus.succeeded,
                        )
                    )
                    .scalar()
                )

                # Determine fee status
                if total_paid >= fee.amount:
                    fee_status = FeePaymentStatus.paid
                elif total_paid > 0:
                    fee_status = FeePaymentStatus.partial
                else:
                    fee_status = FeePaymentStatus.unpaid

                # Add fee data along with associated payments and calculated fee status
                result.append(
                    {
                        "fee": fee,
                        "student": student if student else None,
                        "total_paid": total_paid,
                        "fee_status": fee_status,
                    }
                )

        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def search_fees(
    db: Session, search_fee: fee_schemas.SearchFeesInput, skip: int, limit: int
):

    try:
        # Get the session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Build the base query for searching student fees with joins to related models
        query = db.query(FeeModel).filter(
            # Apply filters for various fields like fee name, amount, etc.
            (cast(FeeModel.amount, String).ilike(f"%{search_fee.search}%"))
            | (FeeModel.name.ilike(f"%{search_fee.search}%"))
            | (FeeModel.description.ilike(f"%{search_fee.search}%"))
        )
        if search_fee.category:
            query = query.filter(FeeModel.category == search_fee.category)
        if search_fee.applicable_to:
            query = query.filter(FeeModel.applicable_to == search_fee.applicable_to)

        # Ensure the query is filtered by the current session
        query = query.filter(FeeModel.session_id == setting.session_id)

        # Sorting logic based on the column specified

        if search_fee.sort_by == "name":
            column = getattr(FeeModel, "name", None)
        elif search_fee.sort_by == "applicable_to":
            column = getattr(FeeModel, "applicable_to", None)
        elif search_fee.sort_by == "category":
            column = getattr(FeeModel, "category", None)

        # Apply sorting direction
        if search_fee.order == "asc":
            query = query.order_by(asc(column))
        elif search_fee.order == "desc":
            query = query.order_by(desc(column))

        # Execute the query with pagination
        fees = query.all()

        return fees
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_fee(db: Session, fee_id: int):

    try:
        # Retrieve fee by id from the database

        fee = db.query(FeeModel).filter(FeeModel.id == fee_id).first()

        if fee is None:
            raise HTTPException(status_code=404, detail="Fee not found")

        return fee
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def update_fee(db: Session, fee_id: int, fee: fee_schemas.FeeInput):

    try:
        # Check if the Fee exists
        if not db.query(FeeModel).filter(FeeModel.id == fee_id).first():
            raise HTTPException(status_code=404, detail="Fee not found")

        # Check session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Update the Fee attributes
        db_fee = db.query(FeeModel).filter(FeeModel.id == fee_id).first()
        db_fee.name = fee.name
        db_fee.category = fee.category
        db_fee.applicable_to = fee.applicable_to
        db_fee.amount = fee.amount

        db.commit()  # Commit the changes to the database
        db.refresh(db_fee)  # Refresh the Fee instance

        return db_fee  # Return the updated Fee object

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def delete_fee(db: Session, fee_id: int) -> bool:

    try:
        # Check if the Fee exists
        fee = db.query(FeeModel).filter_by(id=fee_id).first()
        if not fee:
            raise HTTPException(status_code=404, detail="Fee not found")

        # Check if the Fee is referenced in any other table
        is_referenced = (
            db.query(PaymentModel).filter(PaymentModel.fee_id == fee_id).first()
        )

        if is_referenced:
            raise HTTPException(
                status_code=400,
                detail="Fee is referenced in other records and cannot be deleted",
            )

        # Perform the deletion
        db.delete(fee)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception
