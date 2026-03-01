from fastapi import HTTPException, Query
from sqlalchemy.orm import Session
from app.models.v1.legal_document import (
    LegalType,
    LegalAudience,
    LegalDocument as LegalDocumentModel,
)
from app.schemas.v1 import legal_document as legal_document_schemas


def get_legal_document(
    db: Session,
    type: LegalType,
    audience: LegalAudience
):
    """
    Retrieve the latest legal document by type and audience.

    Args:
        db (Session): SQLAlchemy database session.
        type (LegalType): The type of legal document ('terms' or 'privacy').
        audience (LegalAudience): The intended audience ('school' or 'student').

    Returns:
        LegalDocument: The most recently updated legal document matching the given type and audience.

    Raises:
        HTTPException (404): If no matching document is found.
        HTTPException (400): For unexpected database or server errors.
    """
    try:
        document = (
            db.query(LegalDocumentModel)
            .filter(
                LegalDocumentModel.type == type,
                LegalDocumentModel.audience == audience
            )
            .order_by(LegalDocumentModel.updated_at.desc())
            .first()
        )
        if not document:
            raise HTTPException(status_code=404, detail="Legal document not found.")
        return document

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def update_legal_document(
    db: Session, 
    legal_document_request: legal_document_schemas.LegalDocumentInput
):
    """
    Update a legal document (content and/or version).

    Args:
        db (Session): SQLAlchemy database session.
        document_id (int): ID of the document to update.
        legal_document_request (LegalDocumentInput): Fields to update (content and/or version).

    Returns:
        LegalDocument: The updated legal document.

    Raises:
        HTTPException (404): If the document with the given ID is not found.
        HTTPException (400): For unexpected database or server errors.
    """
    try:
        document = (
            db.query(LegalDocumentModel)
            .filter(
                LegalDocumentModel.type == legal_document_request.type,
                LegalDocumentModel.audience == legal_document_request.audience
            )
            .order_by(LegalDocumentModel.updated_at.desc())
            .first()
        )
        if not document:
            document = LegalDocumentModel(
                type=legal_document_request.type,
                audience=legal_document_request.audience,
                content=legal_document_request.content,
                version=legal_document_request.version
            )
            db.add(document)
            db.commit()

        if legal_document_request.content is not None:
            document.content = legal_document_request.content
        if legal_document_request.version is not None:
            document.version = legal_document_request.version

        db.commit()
        db.refresh(document)
        return document

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))