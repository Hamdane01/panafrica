from sqlalchemy.orm import Session
from app.models.v1.document_to_provide import DocumentToProvide as DocumentToProvideModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.student_document_provided import StudentDocumentProvided as StudentDocumentProvidedModel
from app.schemas.v1 import document_to_provide as document_to_provide_schemas
from typing import List, Optional
from fastapi import HTTPException
from app.utils.helpers import document_to_provide_name_exists

def create_document_to_provide(db: Session, document_to_provide: document_to_provide_schemas.DocumentToProvideInput):
    try:
        # Check if a document with the same name already exists
        if document_to_provide_name_exists(db, document_to_provide.name):
            raise HTTPException(status_code=400, detail="Document To Provide already exists.")
        
        # Create a new DocumentToProvide entry
        db_document_to_provide = DocumentToProvideModel(
            name=document_to_provide.name,
            copies_number=document_to_provide.copies_number,
            is_required=document_to_provide.is_required
        )
        
        # Add and commit the new document entry to the database
        db.add(db_document_to_provide)
        db.commit()
        
        # Refresh the session to get the newly created document's data
        db.refresh(db_document_to_provide)
        
        # Return the newly created document
        return db_document_to_provide
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_documents_to_provide(db: Session,search:str, skip: int, limit: int):
    try:
        # Query the database to get a list of documents to provide with pagination

        query = db.query(DocumentToProvideModel)
        
        if search is not None:
            query = query.filter(
                (DocumentToProvideModel.name.ilike(f"%{search}%"))
            )
        
        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        documents_to_provide = query.all()
        
        # Return the list of documents to provide
        return documents_to_provide
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_document_to_provide(db: Session, document_to_provide_id: int):
    try:
        # Query the database to find a document by its ID
        db_document_to_provide = db.query(DocumentToProvideModel).filter(DocumentToProvideModel.id == document_to_provide_id).first()
        
        # Raise a 404 error if the document is not found
        if db_document_to_provide is None:
            raise HTTPException(status_code=404, detail="Document To Provide not found")
        
        # Return the found document
        return db_document_to_provide
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
def get_document_to_provide_by_short_name(db: Session, short_name: str):
        # Query the database to find a document by its short name
        db_document_to_provide = db.query(DocumentToProvideModel).filter(DocumentToProvideModel.short_name == short_name).first()
        
        # Raise a 404 error if the document is not found
        if db_document_to_provide is None:
            raise HTTPException(status_code=404, detail="Document To Provide not found")
        
        # Return the found document
        return db_document_to_provide
  


def update_document_to_provide(db: Session, document_to_provide_id: int, document_to_provide: document_to_provide_schemas.DocumentToProvideInput):
    try:
        # Check if the document to provide exists in the database
        if not db.query(DocumentToProvideModel).filter(DocumentToProvideModel.id == document_to_provide_id).first():
            raise HTTPException(status_code=404, detail="Document To Provide not found")
        
        # Check if the new name for the document already exists, excluding the current document
        if document_to_provide_name_exists(db, document_to_provide.name, exclude_id=document_to_provide_id):
            raise HTTPException(status_code=400, detail="Document To Provide already exists.")

        # Retrieve the document to update
        db_document_to_provide = db.query(DocumentToProvideModel).filter(DocumentToProvideModel.id == document_to_provide_id).first()
        
        # Update the document's attributes
        db_document_to_provide.name = document_to_provide.name
        db_document_to_provide.copies_number = document_to_provide.copies_number
        db_document_to_provide.is_required = document_to_provide.is_required
        
        # Commit the changes to the database
        db.commit()
        
        # Refresh the instance to reflect the updated values
        db.refresh(db_document_to_provide)
        
        # Return the updated document
        return db_document_to_provide
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_document_to_provide(db: Session, document_to_provide_id: int):
    try:
        # Check if the document to provide exists in the database
        if not db.query(DocumentToProvideModel).filter_by(id=document_to_provide_id).first():
            raise HTTPException(status_code=404, detail="Document To Provide not found")

        # Check if the document to provide is referenced in any other table
        is_referenced = db.query(StudentDocumentProvidedModel).filter(StudentDocumentProvidedModel.document_to_provide_id == document_to_provide_id).first()
        
        # If the document is referenced, prevent deletion and raise an error
        if is_referenced:
            raise HTTPException(status_code=400, detail="Document To Provide is referenced in other records and cannot be deleted")

        # Retrieve the document to delete
        document_to_provide = db.query(DocumentToProvideModel).filter_by(id=document_to_provide_id).first()
        
        # Delete the document from the database
        db.delete(document_to_provide)
        
        # Commit the changes to the database
        db.commit()
        
        # Return success
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


