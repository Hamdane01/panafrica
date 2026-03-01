from sqlalchemy.orm import Session
from app.models.v1.contact_message import ContactMessage as ContactMessageModel
from app.schemas.v1 import contact_message as contact_message_schemas
from fastapi import HTTPException

def create_contact_message(db: Session, contact_message: contact_message_schemas.ContactMessageInput):
    
    try:

        # Create the new contact message entry
        db_contact_message = ContactMessageModel(
            name=contact_message.name,
            email=contact_message.email,
            phone=contact_message.phone,
            object=contact_message.object,
            message=contact_message.message,
        )

        # Add the contact message to the session and commit the transaction
        db.add(db_contact_message)
        db.commit()
        db.refresh(db_contact_message)

        return db_contact_message
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_contact_messages(db: Session, skip: int, limit: int):
    
    try:
        # Retrieve contact messages from the database, applying pagination
        
        query = db.query(ContactMessageModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        contact_messages = query.all()
        return contact_messages

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))



def get_contact_message(db: Session, contact_message_id: int):
    
    try:
        # Retrieve the contact message by ID
        db_contact_message = db.query(ContactMessageModel).filter(ContactMessageModel.id == contact_message_id).first()
        
        if db_contact_message is None:
            raise HTTPException(status_code=404, detail="Contact Message not found")
        
        return db_contact_message
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def delete_contact_message(db: Session, contact_message_id: int):

    #Deletes a contact message from the database if it is not referenced in other records.

    try:
        # Check if the contact message exists
        if not db.query(ContactMessageModel).filter_by(id=contact_message_id).first():
            raise HTTPException(status_code=404, detail="Contact Message not found")

        # If not referenced, delete the contact message
        contact_message = db.query(ContactMessageModel).filter_by(id=contact_message_id).first()
        db.delete(contact_message)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
