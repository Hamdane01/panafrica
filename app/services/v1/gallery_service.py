from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from fastapi import HTTPException
from app.schemas.v1 import gallery as gallery_schemas
from app.models.v1.gallery import Gallery as GalleryModel
from app.models.v1.website_image import WebsiteImage as WebsiteImageModel

def create_gallery(db: Session, gallery: gallery_schemas.GalleryInput):

    try:

        # Validate sessions if provided
        if gallery.website_image_ids:
            images = db.query(WebsiteImageModel).filter(WebsiteImageModel.id.in_(gallery.website_image_ids)).all()
            if not images:
                raise HTTPException(status_code=404, detail="No valid image found")

        # Create a new Gallery instance
        db_gallery = GalleryModel(
            title=gallery.title,
            description=gallery.description,
            onlive=gallery.onlive,
            status=gallery.status,
        )
    
        # Add and commit the new gallery to the database
        db.add(db_gallery)
        db.commit()
        db.refresh(db_gallery)  # Refresh to get the updated gallery data

        # Associate images if provided
        if gallery.website_image_ids:
            images = db.query(WebsiteImageModel).filter(WebsiteImageModel.id.in_(gallery.website_image_ids)).all()
            db_gallery.website_images=images

        db.commit()  # Commit the association        
        db.refresh(db_gallery)  # Refresh to get the updated gallery data
        return db_gallery
    
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_galleries(db: Session, skip: int, limit: int):
    
    try:
        
        # Retrieve galleries from the database, applying pagination

        query = db.query(GalleryModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        galleries =  query.all()

        return galleries
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def search_galleries(db: Session,search_gallery: gallery_schemas.SearchGalleriesInput, skip: int, limit: int):
    
    try:

        # Build the base query for searching  galleries 
        query = (
            db.query(GalleryModel)
            .filter(
                # Apply filters for various fields like gallery title, description, status, etc.
                (GalleryModel.title.ilike(f"%{search_gallery.search}%")) |
                (GalleryModel.description.ilike(f"%{search_gallery.search}%")) 
            )
        )
        if search_gallery.status:
            query = query.filter(GalleryModel.status == search_gallery.status)
       

        # Sorting logic based on the column specified
        
        if search_gallery.sort_by == "title":
            column = getattr(GalleryModel, "title", None)
        elif search_gallery.sort_by == "status":
            column = getattr(GalleryModel, "status", None)


        # Apply sorting direction
        if search_gallery.order == 'asc':
            query = query.order_by(asc(column))
        elif search_gallery.order == 'desc':
            query = query.order_by(desc(column))

        # Execute the query with pagination
        galleries = query.all()

        return galleries
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    

def get_gallery(db: Session, gallery_id: int):
    
    try:
        # Retrieve gallery by id from the database

        gallery = db.query(GalleryModel).filter(GalleryModel.id == gallery_id).first()

        if gallery is None:
            raise HTTPException(status_code=404, detail="Gallery not found")

        return gallery

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    

def update_gallery(db: Session, gallery_id: int, gallery: gallery_schemas.GalleryInput):
    
    try:
        # Check if the Gallery exists
        if not db.query(GalleryModel).filter(GalleryModel.id == gallery_id).first():
            raise HTTPException(status_code=404, detail="Gallery not found")

        # Validate sessions if provided
        if gallery.website_image_ids:
            images = db.query(WebsiteImageModel).filter(WebsiteImageModel.id.in_(gallery.website_image_ids)).all()
            if not images:
                raise HTTPException(status_code=404, detail="No valid image found")
            
        # Update the Gallery attributes
        db_gallery = db.query(GalleryModel).filter(GalleryModel.id == gallery_id).first()
        db_gallery.title = gallery.title
        db_gallery.description = gallery.description
        db_gallery.onlive = gallery.onlive
        db_gallery.status = gallery.status

       
        # Associate images if provided
        if gallery.website_image_ids:
            images = db.query(WebsiteImageModel).filter(WebsiteImageModel.id.in_(gallery.website_image_ids)).all()
            db_gallery.website_images=images

        db.commit()  # Commit the association        
        db.refresh(db_gallery)  # Refresh to get the updated gallery data

        return db_gallery  # Return the updated Gallery object

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def delete_gallery(db: Session, gallery_id: int) -> bool:
   
    try:
        # Check if the Gallery exists
        gallery = db.query(GalleryModel).filter_by(id=gallery_id).first()
        if not gallery:
            raise HTTPException(status_code=404, detail="Gallery not found")

        # Check if the Gallery is referenced in any other table
        is_referenced = (
            db.query(WebsiteImageModel).filter(WebsiteImageModel.gallery_id == gallery_id).first() 
        )

        if is_referenced:
            raise HTTPException(status_code=400, detail="Gallery is referenced in other records and cannot be deleted")

        # Perform the deletion
        db.delete(gallery)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception