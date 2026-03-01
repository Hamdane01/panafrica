from sqlalchemy.orm import Session
from sqlalchemy import asc, desc, or_, and_
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.models.v1.student_certificate import StudentCertificate as StudentCertificateModel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.schemas.v1 import student_certificate as student_certificate_schemas
from app.schemas.v1 import user as user_schemas
from fastapi import HTTPException,Response
from datetime import date
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.city import City as CityModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.certificate import Certificate as CertificateModel
from app.models.v1.notification_setting import (
    NotificationSetting as NotificationSettingModel,
)
from app.services.v1 import student_service
from app.models.v1.user_role import *
from app.models.v1.user import User as UserModel
from app.models.v1.notification import Notification as NotificationModel
from app.models.v1.role import Role as RoleModel
from app.models.v1.user_notification import UserNotification as UserNotificationModel
from app.models.v1.student_filiere import ApplicationStatus
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import os, re
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import Paragraph
from reportlab.lib import colors
from app.utils.helpers import draw_wrapped_text_centered,generate_certificate_number
from typing import Optional,Dict
import logging
from app.utils.helpers import user_has_role
from app.utils.mail_sms import send_email, send_sms
from sqlalchemy.sql import func
from app.utils.security import  verify_access_token
from app.utils.config import settings
import qrcode
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64

key = b"ThisIsASecretKey"  # Must be 16, 24, or 32 bytes
iv = b"ThisIsAnInitVect"  # Must be 16 bytes

# Create a logger instance
logger = logging.getLogger(__name__)

def create_student_certificate(db: Session, student_certificate: student_certificate_schemas.StudentCertificateInput):
    
    try:

        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Step 2: Validate that the certificate exists.
        certificate = db.query(CertificateModel).filter(CertificateModel.id==student_certificate.certificate_id).first()
        if not certificate:
            raise HTTPException(status_code=404, detail="No valid Certificate found")
        
        # Step 3: Validate that all provided student session IDs are valid.
        student_sessions = db.query(StudentSessionModel).filter(StudentSessionModel.id.in_(student_certificate.student_session_ids)).all()
        if not student_sessions or len(student_sessions) != len(student_certificate.student_session_ids):
            raise HTTPException(status_code=404, detail="One or more invalid Student found")
        
        # Step 4: Process each selected student session
        for student_session_id in student_certificate.student_session_ids:

            # Check if student has completed registration
            student = db.query(StudentModel).join(StudentSessionModel).join(StudentSessionModel.filiere)\
                .join(FiliereSchoolSiteSessionModel, FiliereModel.id == FiliereSchoolSiteSessionModel.filiere_id)\
                .filter(StudentSessionModel.id == student_session_id, StudentSessionModel.session_id==setting.session_id,
                        StudentSessionModel.filiere_id != None).first()
        
            if student:

                # Step 5: Check or create/update the StudentCertificate record for the student.
                db_student_certificate = db.query(StudentCertificateModel).join(StudentSessionModel)\
                    .filter(StudentCertificateModel.student_session_id == student_session_id, 
                            StudentSessionModel.session_id==setting.session_id,StudentCertificateModel.certificate_id == student_certificate.certificate_id).first()
                   
                
                if db_student_certificate:
                    db_student_certificate.remarks = student_certificate.remarks
                else:
                    # Create the new certificate content entry
                    db_student_certificate = StudentCertificateModel(
                        student_session_id=student_session_id,
                        certificate_id=student_certificate.certificate_id,
                        issue_date=date.today(),
                        certificate_number=generate_certificate_number(db),
                        remarks=student_certificate.remarks,
                    )

                    # Add the certificate content to the session and commit the transaction
                    db.add(db_student_certificate)
                    
                db.commit()
                db.refresh(db_student_certificate)    
        
        # Return the updated list of student filieres
        student_certificates = db.query(StudentCertificateModel).filter_by(certificate_id=student_certificate.certificate_id).all()
        return student_certificates
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_student_certificates(db: Session, skip: int, limit: int, student_id: Optional[int]=None):
    
    try:
        # Retrieve certificate contents from the database, applying pagination

        query = db.query(StudentCertificateModel).join(StudentSessionModel)
        
        if student_id is not None:
            query = query.filter(StudentSessionModel.student_id==student_id)
        
        query= query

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
    

    
# Searches for student certificates based on various filters and sorting options.

# Args:
#     db (Session): The database session for interacting with the database.
#     search_student_certificate (SearchStudentCertificatesInput): The search criteria, including filters for student, certificate, and related fields.
#     skip (int, optional): The number of records to skip. Defaults to 0.
#     limit (int, optional): The maximum number of records to return. Defaults to 10.

# Returns:
#     List[StudentCertificateModel]: A filtered and sorted list of student certificates based on the given search criteria.

# Raises:
#     HTTPException:
#         - 404: If no session setting is found.
#         - 400: If an error occurs during the query, a 400 status code is returned with the error details.
def search_student_certificates(db: Session, search_student_certificate: student_certificate_schemas.SearchStudentCertificatesInput, 
                                 skip: int, limit: int, current_user:Optional[user_schemas.User]=None):
    try:
        # Get the session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Build the base query for searching student certificates with joins to related models
        query = (
            db.query(StudentCertificateModel)
            .join(StudentSessionModel)
            .join(CertificateModel)
            .join(StudentSessionModel.student)
            .join(StudentModel.nationality)
            .filter(
                # Apply filters for various fields like certificate number, remarks, student name, email, phone, etc.
                (StudentCertificateModel.certificate_number.ilike(f"%{search_student_certificate.search}%")) |
                (StudentCertificateModel.remarks.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.first_name.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.last_name.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.email.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.phone.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.birth_place.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.identity_number.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.postal_code.ilike(f"%{search_student_certificate.search}%")) |
                (StudentModel.address.ilike(f"%{search_student_certificate.search}%"))
            )
            .join(StudentSessionModel.filiere)
            .join(FiliereModel.training_level)
            .join(StudentFiliereModel, and_(
                StudentFiliereModel.student_id == StudentModel.id,
                StudentFiliereModel.status == ApplicationStatus.enrolled
            ))
            .join(FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)
            
            .join(FiliereSchoolSiteSessionModel.school_site)
            
            .join(FiliereModel.training_level)
            .join(FiliereModel.domain)
            .join(CountryModel, CountryModel.id == NationalityModel.country_id)
            .join(CityModel, CityModel.id == StudentModel.city_id)
        )

        # Apply filters for specific fields if provided
        if search_student_certificate.student_id:
            query = query.filter(StudentModel.id == search_student_certificate.student_id)
        if search_student_certificate.gender:
            query = query.filter(StudentModel.gender == search_student_certificate.gender)
        if search_student_certificate.country_id:
            query = query.filter(NationalityModel.country_id == search_student_certificate.country_id)
        if search_student_certificate.nationality_id:
            query = query.filter(StudentModel.nationality_id == search_student_certificate.nationality_id)
        if search_student_certificate.city_id:
            query = query.filter(StudentModel.city_id == search_student_certificate.city_id)
        if search_student_certificate.school_site_id:
            query = query.filter(SchoolSiteModel.id == search_student_certificate.school_site_id)
        if search_student_certificate.filiere_id:
            query = query.filter(FiliereSchoolSiteSessionModel.filiere_id == search_student_certificate.filiere_id)
        if search_student_certificate.domain_id:
            query = query.filter(FiliereModel.domain_id == search_student_certificate.domain_id)
        if search_student_certificate.training_level_id:
            query = query.filter(FiliereModel.training_level_id == search_student_certificate.training_level_id)
        if search_student_certificate.certificate_id:
            query = query.filter(StudentCertificateModel.certificate_id == search_student_certificate.certificate_id)

        # Ensure the query is filtered by the current session
        query = query.filter(StudentSessionModel.session_id == setting.session_id)
        
        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query = query.filter(SchoolSiteModel.school_id==current_user.school_id)

        # Sorting logic based on the column specified
        if search_student_certificate.sort_by == "student":
            column = getattr(StudentModel, "first_name", None)
        elif search_student_certificate.sort_by == "gender":
            column = getattr(StudentModel, "gender", None)
        elif search_student_certificate.sort_by == "country":
            column = getattr(CountryModel, "name", None)
        elif search_student_certificate.sort_by == "nationality":
            column = getattr(NationalityModel, "name", None)
        elif search_student_certificate.sort_by == "city":
            column = getattr(CityModel, "name", None)
        elif search_student_certificate.sort_by == "school_site":
            column = getattr(SchoolSiteModel, "name", None)
        elif search_student_certificate.sort_by == "filiere":
            column = getattr(FiliereModel, "name", None)
        elif search_student_certificate.sort_by == "domain":
            column = getattr(DomainModel, "name", None)
        elif search_student_certificate.sort_by == "training_level":
            column = getattr(TrainingLevelModel, "order", None)
        elif search_student_certificate.sort_by == "certificate":
            column = getattr(CertificateModel, "title", None)
            
       

        # Apply sorting direction
        if search_student_certificate.order == 'asc':
            query = query.order_by(asc(column))
        elif search_student_certificate.order == 'desc':
            query = query.order_by(desc(column))

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        # Execute the query with pagination
        student_certificates = query.all()

        return student_certificates
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))



def get_student_certificate(db: Session, student_certificate_id: int):
    
    try:
        # Retrieve the certificate content by ID
        db_student_certificate = db.query(StudentCertificateModel).filter(StudentCertificateModel.id == student_certificate_id).first()
        
        if db_student_certificate is None:
            raise HTTPException(status_code=404, detail="StudentCertificate not found")
        
        return db_student_certificate
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def delete_student_certificate(db: Session, student_certificate_id: int):

    #Deletes a certificate content from the database if it is not referenced in other records.

    try:
        # Check if the certificate content exists
        if not db.query(StudentCertificateModel).filter_by(id=student_certificate_id).first():
            raise HTTPException(status_code=404, detail="StudentCertificate not found")

        # If not referenced, delete the certificate content
        student_certificate = db.query(StudentCertificateModel).filter_by(id=student_certificate_id).first()
        db.delete(student_certificate)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def generate_certificate(db: Session, student_certificate_id: int, token:str):

    try:

        if not db.query(StudentCertificateModel).filter_by(id=student_certificate_id).first():
            raise HTTPException(status_code=404, detail="Student Certificate not found")

        student_certificate = db.query(StudentCertificateModel).join(StudentSessionModel).join(StudentFiliereModel, and_(
            StudentFiliereModel.student_id == StudentSessionModel.student_id,
            StudentFiliereModel.status == ApplicationStatus.enrolled
            )).join(FiliereSchoolSiteSessionModel, StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id)\
                .filter(StudentCertificateModel.id==student_certificate_id).first()
                
        student_certificate =get_student_certificate(
            db, student_certificate_id=student_certificate_id
        )
    
        # Verify the refresh token
        payload = verify_access_token(token)

        # Extract the user ID from the token payload
        user_id: str = payload.get("sub")

        type: str = payload.get("type")

        if type == "student":
        
            # Fetch the student by ID from the database
            student = student_service.get_student(db, user_id)

            if student:
                #sendNotification(db, title="Certificate read", message=f"Student {student.first_name} {student.last_name} has viewed certificate {student_certificate.certificate.title}")
                sendNotification(db, title="certificate_read_title", message="certificate_read_message",
                                 variables={
                                     "first_name": student.first_name,
                                     "last_name": student.last_name,
                                     "certificate_title": student_certificate.certificate.title
                                     })
     

        # Certificate content details
        student_name=f"{student_certificate.student.first_name} {student_certificate.student.last_name}"

        # Replace placeholders in certificate_body with actual values
        certificate_body = student_certificate.certificate.body.format(
            school_site_name=student_certificate.school_site.name,
            designation="Mr." if student_certificate.student.gender == "male" else "Mme.",        
            student_name=f"{student_certificate.student.first_name} {student_certificate.student.last_name}",
            identity_number=student_certificate.student.identity_number,
            birth_place=student_certificate.student.birth_place,       
            date_of_birth=student_certificate.student.date_of_birth.strftime("%d/%m/%Y"),
            nationality=student_certificate.student.nationality.name,
            filiere_name=student_certificate.student_session.filiere.name,
            formation_duration=student_certificate.student_session.filiere.formation_duration,
            training_level=student_certificate.student_session.filiere.training_level.name,
            session=student_certificate.student_session.session.name,
            issue_date=student_certificate.issue_date.strftime("%d/%m/%Y"),
            certificate_number=student_certificate.certificate_number
        )
        

        # Create a PDF in memory
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        # === School Logo ===
        # Path to the uploaded school logo
        # school_logo_path = (f"upload/{student_certificate.school_site.school.logo}" if student_certificate.school_site.school.logo 
        #                     else f"{settings.FRONTEnd_URL}/images/logos/school-logo.png" )
        
        school_logo_path = "static/images/logos/school-logo.png"

        school_logo_width = 1.8 * inch
        school_logo_height = 1.2 * inch

        # Position: left side of the header, slightly from the top
        school_logo_x = width / 8 - school_logo_width / 2
        school_logo_y = height - school_logo_height + 5

        # Draw school logo
        p.drawImage(school_logo_path, school_logo_x, school_logo_y,
            width=school_logo_width, height=school_logo_height)
        
         # === Application Logo ===
        # Path to the static app logo
        url ="static/images/logos/logo-panafrica-canpus-white.png"
        logo_path = url
        

        logo_width = 2 * inch
        logo_height = 0.6 * inch

        # Position: top-right corner
        logo_x = width - logo_width - 20
        logo_y = height - 65

        # Draw app logo
        p.drawImage(logo_path, logo_x, logo_y, width=logo_width, height=logo_height)

        # Prepare styles
        styles = getSampleStyleSheet()
        style = styles["Normal"]
        style.fontName = "Helvetica-Bold"
        style.fontSize = 16
        style.leading = 18  # Line height (leading) = fontSize + spacing (adjust as needed)
        style.textColor = colors.HexColor("#003366")
        style.alignment = TA_CENTER  # Center-align text

        # School site name (long text will wrap)
        school_site_name = student_certificate.school_site.name
        para = Paragraph(school_site_name, style)

        # Define max width (space between the logos)
        left_bound = school_logo_x + school_logo_width 
        right_bound = logo_x
        available_width = right_bound - left_bound

        # Define height for paragraph box (adjust as needed)
        para_width = available_width
        para_height = 60  # Enough height for 2 lines

        # Define X and Y position
        school_site_name_x = left_bound
        school_site_name_y = height - 65  # Adjust based on your layout
        
        para_width, para_height = para.wrap(available_width, school_logo_height)

        # Draw the wrapped school site name
        para.wrapOn(p, para_width, para_height)
        para.drawOn(p, school_site_name_x, school_logo_y + school_logo_height / 2  - (para_height /2 ))

       

        # Optional: Add a horizontal line under the header for separation
        p.setLineWidth(1)  # Line thickness
        p.setStrokeColor(colors.HexColor("#003366"))  # Custom color for the line
        p.line(30, school_site_name_y - 10, width - 30, school_site_name_y - 10)  # Draw the line across the page

        # Add certificate title below the header
        p.setFont("Helvetica-Bold", 20)
        p.setFillColor(colors.black)
        p.drawCentredString(width / 2.0, school_site_name_y - 90, student_certificate.certificate.title)

        # Add certificate body with text wrapping
        p.setFont("Helvetica", 16)
        styles = getSampleStyleSheet()  # Get default style for Paragraph
        style = styles["Normal"]

        # Customize the font size and leading (line height)
        style.fontSize = 14  # Set the desired font size for the certificate body
        style.leading = 25  # Set the line height (leading)

        # Create a Paragraph object for the certificate body text (this handles text wrapping)
        certificate_paragraph = Paragraph(certificate_body, style)

        # Create a frame for where the text will be drawn and set dimensions for it
        from reportlab.platypus import Frame
        frame = Frame(30, height - 400, width - 60, 200)  # (x, y, width, height)

        # Draw the paragraph inside the frame (this will wrap the text automatically)
        frame.addFromList([certificate_paragraph], p)

        # Add issue date and signature
        p.setFont("Helvetica-Bold", 14)
        p.drawString(300, height - 460, f"Fait le : {student_certificate.issue_date.strftime('%d/%m/%Y')}")

        # Path to the signature image (update with your file path)
        

        if student_certificate.school_site.signature:
            signature_image_path = f"upload/{student_certificate.school_site.signature}" 
        

        # Set the position for the signature
        signature_x = 330  # X-coordinate (adjust as needed)
        signature_y = height - 600  # Y-coordinate (adjust as needed)

        # Add the signature image to the PDF
        if student_certificate.school_site.signature:
            p.drawImage(signature_image_path, signature_x, signature_y, width=3*inch, height=1.5*inch)  # Adjust the width and height as necessary
        
        #QR Code 
        # Generate QR code
        hash_code =encrypt_aes(student_certificate.certificate_number)

        qr_buffer = generate_qr_code(hash_code)

        # Load QR as image
        qr_image = ImageReader(qr_buffer)

        # Draw QR code onto PDF (position: bottom-left)
        p.drawImage(qr_image, x=25, y=60, width=55, height=55)
        
        # Set font and size
        p.setFont("Helvetica-Bold", 10) 

        # Optional: Add hash code
        p.drawString(80, 98, hash_code)
        
        # Set font and size
        p.setFont("Helvetica", 10) 

        # Optional: Add text
        p.drawString(80, 84, "La vérification de l'authenticité du certificat se fait à l'aide du code affiché ci-dessus via l'url : ")
        
        # Set font and size
        p.setFont("Helvetica-Bold", 10) 

        # Optional: Add text
        p.drawString(80, 70, f"{settings.FRONTEnd_URL}/certificate-authenticity")
        
        p.setLineWidth(1)
        p.setStrokeColor(colors.HexColor("#000000"))  # Custom color for the line
        p.line(30, 58, width - 30, 58)  # Draw the line across the page
        
        # Add footer
        font_path = os.path.join('fonts/helvetica/', 'Italic.ttf')
        pdfmetrics.registerFont(TTFont('Helvetica-Italic', font_path))

        # Footer content
        # Replacing placeholders in the footer text
        footer_text = student_certificate.certificate.footer.format(
            school_site_name=school_site_name, 
            email = student_certificate.school_site.emails[0] if student_certificate.school_site and student_certificate.school_site.emails else '',
            phone = student_certificate.school_site.phones[0] if student_certificate.school_site and student_certificate.school_site.phones else '',
            website=student_certificate.school_site.website,
            address=student_certificate.school_site.address,
        )

        # Set font and color for the footer
        p.setFont("Helvetica-Italic", 10)
        p.setFillColor(colors.grey)

        # Positioning for the footer
        footer_y_position = 40  # Starting Y position for the footer
        line_height = 12  # Height between lines

        # Draw the centered footer text
        draw_wrapped_text_centered(p, footer_text, footer_y_position,max_width=width-60, line_height=12, page_width=width)
        

        # Save the PDF
        p.showPage()
        p.save()

        buffer.seek(0)

        # Return the PDF as a response
        headers = {
            'Content-Disposition': f'inline; filename="{student_name}_certificate.pdf"'
        }
        return Response(buffer.getvalue(), media_type="application/pdf", headers=headers)
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error("An error occurred: %s", str(e), exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))


def sendNotification(db:Session, title:str, message:str, variables:Optional[Dict] = None):
    try:
        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Certificate read")
            .first()
        )
        # Fetch the 'school' role from the database
        school_role = (
            db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).first()
        )

        # Retrieve the users who are either admins or the school user
        users = (
            db.query(UserModel)
            .join(user_roles)
            .filter(user_roles.c.role_id != school_role.id )
            
            .all()
        )
        
        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=title,
                    message=message,
                    variables=variables,
                    sent_at=func.now(),
                )
                db.add(notification)  # Add the notification to the database session
                db.commit()  # Commit the transaction to save the notification
                db.refresh(
                    notification
                )  # Refresh the notification instance to update it with the generated ID

                if users:
                    # Create user notifications
                    for user in users:
                        user_notification = UserNotificationModel(
                            user_id=user.id, notification_id=notification.id
                        )
                        db.add(user_notification)
                        # Email logic

                        db.commit()

            if notification_setting.default_enable_email:
                # send mail to users for send notification
                if users:
                    for user in users:
                        send_email(user.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to users for send notification
                if users:
                    for user in users:
                        send_sms(user.phone, message)

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error("An error occurred: %s", str(e), exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))
    
# Generate QR code image into memory
def generate_qr_code(data: str) -> BytesIO:
    
    full_url = f"{settings.FRONTEnd_URL}/certificate-authenticity?code={data}"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(full_url)
    qr.make(fit=True)
    
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_buffer = BytesIO()
    qr_img.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)
    return qr_buffer


# def encode_base64(text: str) -> str:
#     return base64.urlsafe_b64encode(text.encode()).decode()

# def decode_base64(encoded: str) -> str:
#     padding = '=' * (-len(encoded) % 4)
#     return base64.urlsafe_b64decode(encoded + padding).decode()

def encrypt_aes(text: str) -> str:
    cipher = AES.new(key, AES.MODE_CBC, iv)
    encrypted = cipher.encrypt(pad(text.encode(), AES.block_size))
    return base64.urlsafe_b64encode(encrypted).decode()

def decrypt_aes(encrypted_text: str) -> str:
    cipher = AES.new(key, AES.MODE_CBC, iv)
    encrypted = base64.urlsafe_b64decode(encrypted_text)
    decrypted = unpad(cipher.decrypt(encrypted), AES.block_size)
    return decrypted.decode()

def verify_code(db: Session, code: str):
    try:
        
        # Attempt to decrypt the AES-encoded code
        decoded_code = decrypt_aes(code)

        # Query the database for a matching certificate number
        student_certificate = (
            db.query(StudentCertificateModel)
            .filter(StudentCertificateModel.certificate_number == decoded_code)
            .first()
        )

        # Raise 404 if no certificate is found
        if not student_certificate:
            raise HTTPException(status_code=404, detail="No certificate exists for this code")

        return student_certificate  # Certificate found, validation succeeded

    except HTTPException:
        raise  # Re-raise known HTTP errors as-is

    except Exception as e:
        db.rollback()  # Rollback in case of DB-related errors
        raise HTTPException(status_code=400, detail="Invalid or malformed code")
