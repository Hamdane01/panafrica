from sqlalchemy import Table, Column, Integer, ForeignKey
from app.utils.database import Base

# Definition of the many-to-many association table between 'Gallery' and 'WebsiteImage'
gallery_website_images = Table(
    'gallery_website_images',
    Base.metadata,
    Column('gallery_id', Integer, ForeignKey('galleries.id'), primary_key=True),
    Column('website_image_id', Integer, ForeignKey('website_images.id'), primary_key=True)
)