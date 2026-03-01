from sqlalchemy.orm import Session
from app.models.v1.certificate import Certificate as CertificateModel
from app.models.v1.student_certificate import (
    StudentCertificate as StudentCertificateModel,
)
from app.schemas.v1 import certificate as certificate_schemas
from fastapi import HTTPException
from datetime import date


def create_certificate(db: Session, certificate: certificate_schemas.CertificateInput):

    try:

        # Create the new certificate content entry
        db_certificate = CertificateModel(
            title=certificate.title,
            body=certificate.body,
            issue_date=date.today(),
            footer=certificate.footer,
        )

        # Add the certificate content to the session and commit the transaction
        db.add(db_certificate)
        db.commit()
        db.refresh(db_certificate)

        return db_certificate
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_certificates(db: Session, search: str, skip: int, limit: int):

    try:
        # Retrieve certificate contents from the database, applying

        query = db.query(CertificateModel)

        if search:
            query = query.filter(
                # Apply filters for various fields like fee title, body, footer, etc.
                (CertificateModel.title.ilike(f"%{search}%"))
                | (CertificateModel.body.ilike(f"%{search}%"))
                | (CertificateModel.footer.ilike(f"%{search}%"))
            )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        certificates = query.all()
        return certificates
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_certificate(db: Session, certificate_id: int):

    try:
        # Retrieve the certificate content by ID
        db_certificate = (
            db.query(CertificateModel)
            .filter(CertificateModel.id == certificate_id)
            .first()
        )

        if db_certificate is None:
            raise HTTPException(status_code=404, detail="Certificate not found")

        return db_certificate
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def update_certificate(
    db: Session, certificate_id: int, certificate: certificate_schemas.CertificateInput
):

    # Update an existing certificate content.

    try:
        db_certificate = (
            db.query(CertificateModel)
            .filter(CertificateModel.id == certificate_id)
            .first()
        )
        if db_certificate is None:
            raise HTTPException(status_code=404, detail="Certificate content not found")

        db_certificate.title = certificate.title  # Update the title
        db_certificate.body = certificate.body  # Update the body
        db_certificate.footer = certificate.footer  # Update the footer

        db.commit()  # Commit the changes
        db.refresh(db_certificate)  # Refresh to get the updated data
        return db_certificate
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))


def delete_certificate(db: Session, certificate_id: int):

    # Deletes a certificate content from the database if it is not referenced in other records.

    try:

        certificate = db.query(CertificateModel).filter_by(id=certificate_id).first()

        # Check if the certificate content exists
        if not certificate:
            raise HTTPException(status_code=404, detail="Certificate not found")

        if certificate.short_name:
            raise HTTPException(
                status_code=404, detail="Cannot delete this Certificate"
            )

        # Check for references to this Certificate in other tables.
        is_referenced = (
            db.query(StudentCertificateModel)
            .filter(StudentCertificateModel.certificate_id == certificate_id)
            .first()
        )

        if is_referenced:
            raise HTTPException(
                status_code=400,
                detail="Certificate is referenced in other records and cannot be deleted",
            )  # Reference error.

        # If not referenced, delete the certificate content
        certificate = db.query(CertificateModel).filter_by(id=certificate_id).first()
        db.delete(certificate)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
