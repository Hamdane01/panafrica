from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from fastapi import HTTPException, UploadFile, Form, File
from app.schemas.v1 import website_image as website_image_schemas
from app.models.v1.website_image import WebsiteImage as WebsiteImageModel,ContentStatus
from app.models.v1.gallery import Gallery as GalleryModel
from app.utils.config import settings
import uuid;
import shutil
import os;
from typing import Optional
from fastapi.responses import FileResponse
from urllib.parse import urlparse
from app.models.v1.gallery_website_image import *


# Define the allowed image types
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif"}

def create_website_image(db: Session, title: Optional[str] = Form(None),
    sub_title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    #gallery_id: Optional[int] = Form(None),
    status: Optional[ContentStatus] = Form(ContentStatus.active),
    image_file: UploadFile = File(...)):

    try:
        # Check if the specified gallery exists
        # if gallery_id:
        #    galleries = db.query(GalleryModel).filter(GalleryModel.id == gallery_id).all()
        #    if not galleries:
        #         raise HTTPException(status_code=404, detail="No valid gallery found")
           
        # Validate the file type
        if image_file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only JPEG, PNG, and GIF images are allowed."
            )
        

        # Save the file and get the file path or URL

        file_extension = image_file.filename.split(".")[-1]  # Get file extension
        unique_filename = f"{uuid.uuid4()}.{file_extension}"  # Create unique filename
    
        file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name
        
        # Save the file to disk
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(image_file.file, file_object)

        
    
        # Create WebsiteImage instance
        db_website_image = WebsiteImageModel(
            title=title,
            sub_title=sub_title,
            description=description,
            image_url=file_location,
            status=status,
            #gallery_id=gallery_id,
            #created_by_id=1  
        )
    
        # Add to DB and commit
        db.add(db_website_image)
        db.commit()
        db.refresh(db_website_image)

        #db_website_image.galleries = galleries 
    
        return db_website_image
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_website_images(db: Session, skip: int, limit: int):
    
    try:
        
        # Retrieve website_images from the database, applying pagination

        query = db.query(WebsiteImageModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        website_images =  query.all()

        return website_images
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def search_website_images(db: Session,search_website_image: website_image_schemas.SearchWebsiteImagesInput, skip: int, limit: int):
    
    try:

        # Build the base query for searching  website_images 
        query = (
            db.query(WebsiteImageModel)
            .outerjoin(gallery_website_images)
            
        )
        if search_website_image.search:
            query = query.filter(
                # Apply filters for various fields like website_image title, description, status, etc.
                (WebsiteImageModel.title.ilike(f"%{search_website_image.search}%")) |
                (WebsiteImageModel.sub_title.ilike(f"%{search_website_image.search}%")) |
                (WebsiteImageModel.description.ilike(f"%{search_website_image.search}%")) 
            )


        if search_website_image.status:
            query = query.filter(WebsiteImageModel.status == search_website_image.status)

        if search_website_image.gallery_id:
            query = query.filter(gallery_website_images.c.gallery_id == search_website_image.gallery_id)


        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)
       

        # Sorting logic based on the column specified
        
        if search_website_image.sort_by == "title":
            column = getattr(WebsiteImageModel, "title", None)
        elif search_website_image.sort_by == "status":
            column = getattr(WebsiteImageModel, "status", None)
        elif search_website_image.sort_by == "gallery":
            column = getattr(GalleryModel, "title", None)


        # Apply sorting direction
        if search_website_image.order == 'asc':
            query = query.order_by(asc(column))
        elif search_website_image.order == 'desc':
            query = query.order_by(desc(column))

        # Execute the query with pagination
        website_images = query.all()

        return website_images
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    

def get_website_image(db: Session, website_image_id: int):
    
    try:
        # Retrieve website_image by id from the database

        website_image = db.query(WebsiteImageModel).filter(WebsiteImageModel.id == website_image_id).first()

        if website_image is None:
            raise HTTPException(status_code=404, detail="WebsiteImage not found")

        return website_image
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    

def update_website_image(db: Session, website_image_id: int, title: Optional[str] = Form(None),
    sub_title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    #gallery_id: Optional[int] = Form(None),
    status: Optional[ContentStatus] = Form(ContentStatus.active),
    image_file:  Optional[UploadFile] = File(None)):
    
    try:
        # Check if the WebsiteImage exists
        if not db.query(WebsiteImageModel).filter(WebsiteImageModel.id == website_image_id).first():
            raise HTTPException(status_code=404, detail="WebsiteImage not found")
        
        # Check if the specified gallery exists
        # if gallery_id:
        #    galleries = db.query(GalleryModel).filter(GalleryModel.id == gallery_id).all()
        #    if not galleries:
        #         raise HTTPException(status_code=404, detail="No valid gallery found")
        
        # Update the WebsiteImage attributes
        db_website_image = db.query(WebsiteImageModel).filter(WebsiteImageModel.id == website_image_id).first()

        if title:
            db_website_image.title = title

        if sub_title:
            db_website_image.sub_title = sub_title

        if description:
            db_website_image.description = description

        # if gallery_id:
        #     db_website_image.galleries = galleries

        if status:
            db_website_image.status = status

        if image_file:

            # Validate the file type
            if image_file.content_type not in ALLOWED_IMAGE_TYPES:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid file type. Only JPEG, PNG, and GIF images are allowed."
                )
        

            # Save the file and get the file path or URL

            file_extension = image_file.filename.split(".")[-1]  # Get file extension
            unique_filename = f"{uuid.uuid4()}.{file_extension}"  # Create unique filename
    
            file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name
        
            # Save the file to disk
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(image_file.file, file_object)


       
            db_website_image.image_url = file_location


        db.commit()  # Commit the association        

        db.refresh(db_website_image)  # Refresh the WebsiteImage instance

        return db_website_image  # Return the updated WebsiteImage object
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def delete_website_image(db: Session, website_image_id: int) -> bool:
   
    try:
        # Check if the WebsiteImage exists
        website_image = db.query(WebsiteImageModel).filter_by(id=website_image_id).first()
        if not website_image:
            raise HTTPException(status_code=404, detail="WebsiteImage not found")


        # Perform the deletion
        db.delete(website_image)
        db.commit()
        return True
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception
    

def download_website_image(db: Session, website_image_id: int):
    
    #Downloads a provided document for a specific student based on the document ID.

    try:
        # Retrieve the student document provided from the database
        db_website_image = db.query(WebsiteImageModel).filter(
            WebsiteImageModel.id == website_image_id
        ).first()

        if db_website_image is None:
            raise HTTPException(status_code=404, detail="Student Document Provided not found")

        # Check if the file exists
        if not os.path.exists(db_website_image.image_url):
            raise HTTPException(status_code=404, detail="File not found")
        
        # Parse the URL to get the path component
        parsed_url = urlparse(db_website_image.image_url)
        # Extract the last part of the path as the filename
        filename = os.path.basename(parsed_url.path)

        # Return the file as a response for download
        return FileResponse(
            db_website_image.image_url, 
            media_type='application/octet-stream', 
            filename=filename
        )
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of an error
        raise HTTPException(status_code=400, detail=str(e))