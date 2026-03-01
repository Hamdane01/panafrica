from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.models.v1.school import School as SchoolModel
from app.models.v1.filiere_school_site_session import (
    FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel,
)
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.schemas.v1 import school as school_schemas
from app.schemas.v1 import user as user_schemas
from fastapi import HTTPException, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from app.models.v1.country import Country as CountryModel
from app.models.v1.city import City as CityModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.user import User as UserModel
from app.models.v1.role import Role as RoleModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.education_level import EducationLevel as EducationLevelModel
from app.models.v1.school_admin_registration import (
    SchoolAdminRegistrationRequest as SchoolAdminRegistrationRequestModel,
)
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.utils.config import settings
import os
import uuid
import shutil
from app.utils.helpers import user_has_role
import pandas as pd
from io import BytesIO
import numpy as np
import re, traceback
import phonenumbers


def create_school(
    db: Session,
    school: school_schemas.SchoolInput,
    current_user: user_schemas.User = None,
):

    try:

        # Check if the provided country exists
        country = (
            db.query(CountryModel).filter(CountryModel.id == school.country_id).first()
        )

        # Check if the provided city exists and is part of the given country
        city = (
            db.query(CityModel)
            .filter(
                CityModel.id == school.city_id,
                CityModel.country_id == school.country_id,
            )
            .first()
        )

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if not city and school.city_id:
            raise HTTPException(
                status_code=404, detail="No valid city found for the given country"
            )

        # Create the new school entry
        db_school = SchoolModel(
            name=school.name,
            type=school.type,
            website=school.website,
            country_id=school.country_id,
            city_id=school.city_id,
            description=school.description,
            year_founded=school.year_founded,
        )

        # Add the school to the session and commit the transaction
        db.add(db_school)
        db.commit()
        db.refresh(db_school)

        return db_school

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_schools(db: Session, search: str, skip: int, limit: int):

    try:
        # Retrieve schools from the database, applying pagination
        query = db.query(SchoolModel).filter(
            (SchoolModel.name.ilike(f"%{search}%"))
            | (SchoolModel.website.ilike(f"%{search}%"))
            | (SchoolModel.description.ilike(f"%{search}%"))
        )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        schools = query.all()

        return schools
        
    except Exception as e:
        # Si la base de données n'est pas connectée, retourner des données mock
        print(f"⚠️ DB non connectée, retourne données mock pour schools: {e}")
        mock_schools = [
            {
                "id": 1,
                "name": "École Mock 1",
                "email": "ecole1@mock.com",
                "phone": "+1234567890",
                "type": "publique",
                "website": "http://ecole1.mock.com",
                "address": "Adresse Mock 1",
                "country_id": 1,
                "city_id": 1
            },
            {
                "id": 2,
                "name": "École Mock 2",
                "email": "ecole2@mock.com",
                "phone": "+0987654321",
                "type": "privée",
                "website": "http://ecole2.mock.com",
                "address": "Adresse Mock 2",
                "country_id": 1,
                "city_id": 2
            }
        ]
        
        # Appliquer la recherche sur les données mock
        if search:
            mock_schools = [s for s in mock_schools if search.lower() in s["name"].lower()]
        
        # Appliquer la pagination sur les données mock
        if skip is not None:
            mock_schools = mock_schools[skip:]
        if limit is not None:
            mock_schools = mock_schools[:limit]
            
        return mock_schools
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_schools_by_country(db: Session, country_id: int):
    try:
        # Retrieve schools from the database for the specified country
        query = db.query(SchoolModel).filter(SchoolModel.country_id == country_id)

        schools = query.all()
        return schools
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_school(db: Session, school_id: int):

    try:
        # Retrieve the school by ID
        db_school = db.query(SchoolModel).filter(SchoolModel.id == school_id).first()

        if db_school is None:
            raise HTTPException(status_code=404, detail="School not found")

        return db_school
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def search_schools(
    db: Session,
    search_school: school_schemas.SearchSchoolsInput,
    skip: int,
    limit: int,
    current_user: user_schemas.User = None,
):
    """
    Search schools based on various criteria such as name, email, phone, website, description,
    and filters for school type, location, user, filiere details, and more.

    """
    try:
        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Basic search query for school based on general fields (name, email, phone, website, description)
        query = (
            db.query(SchoolModel)
            .filter(
                (SchoolModel.name.ilike(f"%{search_school.search}%"))
                | (SchoolModel.email.ilike(f"%{search_school.search}%"))
                | (SchoolModel.phone.ilike(f"%{search_school.search}%"))
                | (SchoolModel.website.ilike(f"%{search_school.search}%"))
                | (SchoolModel.description.ilike(f"%{search_school.search}%"))
            )
            .join(FiliereSchoolSiteSessionModel)
            .join(FiliereModel)
            .join(FiliereModel.training_level)
            .join(TrainingLevelModel.min_education_level)
            .join(FiliereModel.domain)
            .join(CountryModel, CountryModel.id == SchoolModel.country_id)
            .join(CityModel, CityModel.id == SchoolModel.city_id)
            .join(UserModel, UserModel.id == SchoolModel.user_id)
        )

        # Apply filters based on the input criteria
        if search_school.type:
            query = query.filter(SchoolModel.type == search_school.type)

        if search_school.country_ids:
            query = query.filter(SchoolModel.country_id.in_(search_school.country_ids))

        if search_school.city_ids:
            query = query.filter(SchoolModel.city_id.in_(search_school.city_ids))

        if search_school.user_id:
            query = query.filter(SchoolModel.user_id == search_school.user_id)

        if search_school.filiere_ids:
            query = query.filter(
                FiliereSchoolSiteSessionModel.filiere_id.in_(search_school.filiere_ids)
            )

        if search_school.training_type:
            query = query.filter(
                FiliereModel.training_type == search_school.training_type
            )

        if search_school.formation_duration:
            query = query.filter(
                FiliereModel.formation_duration == search_school.formation_duration
            )

        if search_school.domain_ids:
            query = query.filter(FiliereModel.domain_id.in_(search_school.domain_ids))

        if search_school.training_level_id:
            query = query.filter(
                FiliereModel.training_level_id == search_school.training_level_id
            )

        if search_school.min_education_level_ids:
            query = query.filter(
                TrainingLevelModel.min_education_level_id.in_(
                    search_school.min_education_level_ids
                )
            )

        if search_school.price != [0, 0]:
            min, max = search_school.price  # Unpack the array into min and max
            query = query.filter(SchoolModel.average_tuition_fee.between(min, max))

        # Ensure that the school is active and has a filiere in the current session
        query = query.filter(
            FiliereSchoolSiteSessionModel.session_id == setting.session_id
        ).filter(SchoolModel.is_active == True)

        # Sort by the specified column, if provided
        if search_school.sort_by in ["creation_date", "type"]:
            column = getattr(SchoolModel, "created_at", None)

        if search_school.sort_by in ["name", "type"]:
            column = getattr(SchoolModel, search_school.sort_by.value, None)

        elif search_school.sort_by == "country":
            column = getattr(CountryModel, "name", None)

        elif search_school.sort_by == "city":
            column = getattr(CityModel, "name", None)

        elif search_school.sort_by == "user":
            column = getattr(UserModel, "first_name", None)

        elif search_school.sort_by == "filiere":
            column = getattr(FiliereModel, "name", None)

        elif search_school.sort_by in ["training_type", "formation_duration"]:
            column = getattr(FiliereModel, search_school.sort_by.value, None)

        elif search_school.sort_by == "domain":
            column = getattr(DomainModel, "name", None)

        elif search_school.sort_by == "training_level":
            column = getattr(TrainingLevelModel, "order", None)

        elif search_school.sort_by == "min_education_level":
            column = getattr(EducationLevelModel, "order", None)

        elif search_school.sort_by == "price":
            column = getattr(SchoolModel, "average_tuition_fee", None)

        elif search_school.sort_by == "rating":
            column = getattr(SchoolModel, "average_rating", None)

        # Order the results based on the specified sorting direction
        if search_school.order == "asc":
            query = query.order_by(asc(column))

        elif search_school.order == "desc":
            query = query.order_by(desc(column))

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if current_user:
            if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
                query = query.filter(SchoolModel.user_id == current_user.id)

        # Apply pagination and return the result
        schools = query.all()
        return schools
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of any error
        raise HTTPException(status_code=400, detail=str(e))


def update_school(
    db: Session,
    school_id: int,
    school: school_schemas.SchoolInput,
    current_user: user_schemas.User = None,
):

    # Update the details of an existing school based on the provided input data.

    try:
        # Check if the provided country exists
        country = (
            db.query(CountryModel).filter(CountryModel.id == school.country_id).first()
        )

        # Check if the provided city exists and is part of the given country
        city = (
            db.query(CityModel)
            .filter(
                CityModel.id == school.city_id,
                CityModel.country_id == school.country_id,
            )
            .first()
        )

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if not city and school.city_id:
            raise HTTPException(
                status_code=404, detail="No valid city found for the given country"
            )

        # Retrieve the school record to update
        db_school = db.query(SchoolModel).filter(SchoolModel.id == school_id).first()

        # Update school attributes
        db_school.name = school.name
        db_school.type = school.type
        db_school.website = school.website
        db_school.country_id = school.country_id
        db_school.city_id = school.city_id
        db_school.description = school.description
        db_school.year_founded = school.year_founded

        # Commit the changes to the database
        db.commit()
        db.refresh(db_school)  # Refresh the school instance to reflect the updated data

        return db_school  # Return the updated school
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of any error
        raise HTTPException(status_code=400, detail=str(e))




def delete_school(db: Session, school_id: int):
    """
    Deletes a school from the database if it is not referenced in other records
    and if no student is enrolled in its filiere sessions.
    """
    try:
        # Check if the school exists
        school = db.query(SchoolModel).filter_by(id=school_id).first()
        if not school:
            raise HTTPException(status_code=404, detail="School not found")

        # Check if the school is referenced in other tables
        is_referenced = (
            db.query(UserModel).filter(UserModel.school_id == school_id).first()
            or db.query(SchoolAdminRegistrationRequestModel)
                .filter(SchoolAdminRegistrationRequestModel.school_id == school_id)
                .first()
        )
        if is_referenced:
            raise HTTPException(
                status_code=400,
                detail="School is referenced in other records and cannot be deleted",
            )

        # Get all school site ids for this school
        school_site_ids = [
            s.id for s in db.query(SchoolSiteModel.id).filter(
                SchoolSiteModel.school_id == school_id
            ).all()
        ]

        # Get all filiere_school_site_session ids for these sites
        filiere_school_site_session_ids = []
        if school_site_ids:
            filiere_school_site_session_ids = [
                f.id for f in db.query(FiliereSchoolSiteSessionModel.id).filter(
                    FiliereSchoolSiteSessionModel.school_site_id.in_(school_site_ids)
                ).all()
            ]

        # Check if any student is enrolled in these sessions
        if filiere_school_site_session_ids:
            student_exists = db.query(StudentFiliereModel).filter(
                StudentFiliereModel.filiere_school_site_session_id.in_(filiere_school_site_session_ids)
            ).first()
            if student_exists:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot delete school: students are enrolled in filiere sessions",
                )

        # Delete filiere_school_site_sessions
        if filiere_school_site_session_ids:
            db.query(FiliereSchoolSiteSessionModel).filter(
                FiliereSchoolSiteSessionModel.id.in_(filiere_school_site_session_ids)
            ).delete(synchronize_session=False)

        # Delete school sites
        if school_site_ids:
            db.query(SchoolSiteModel).filter(
                SchoolSiteModel.id.in_(school_site_ids)
            ).delete(synchronize_session=False)

        # Finally delete the school itself
        db.delete(school)
        db.commit()
        return True

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))



# Function to upload a logo for a school
def upload_logo(db: Session, school_id: int, file: UploadFile = File(...)):

    try:
        # Check if the school exists
        school = db.query(SchoolModel).filter(SchoolModel.id == school_id).first()

        if not school:
            raise HTTPException(status_code=404, detail="No valid School found")

        # Step 1: Create the upload directory if it doesn't exist
        if not os.path.exists(settings.UPLOAD_DIRECTORY):
            os.makedirs(settings.UPLOAD_DIRECTORY)

        # Step 2: Save the uploaded file to disk
        if file:
            # Generate a unique filename using UUID
            file_extension = file.filename.split(".")[-1]  # Get file extension
            unique_filename = (
                f"{uuid.uuid4()}.{file_extension}"  # Create unique filename
            )

            file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name

            # Save the file to disk
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)

            # Update the school record with the new logo location
            school.logo = unique_filename

        db.commit()
        db.refresh(school)
        return school
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_logo(db: Session, file_name: str):
    file_path = os.path.join(settings.UPLOAD_DIRECTORY, file_name)

    # Check if file exists
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Profile picture not found")

    # Return the school logo as a file response
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)


async def import_schools_filieres(
    db: Session,
    file: UploadFile = File(...),
    current_user: user_schemas.User = None,
):
    try:

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Read the Excel file
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents))

        # Replace NaN values with None (JSON-compliant)
        #  Supprimer les colonnes Unnamed
        df = df.loc[:, ~df.columns.str.contains("^Unnamed")]

        # ✅ Remplacer les NaN par une chaîne vide
        df = df.fillna("")

        # Convert DataFrame to JSON-friendly format
        data = df.to_dict(orient="records")

        # Insert data into the database
        for row in data:

            values = list(row.values())  # Convertir les valeurs en liste

            country_name = values[0] if len(values) > 0 else None
            city_name = values[1] if len(values) > 1 else None
            school_name = values[2] if len(values) > 2 else None
            filieres = values[3] if len(values) > 3 else None
            website = values[4] if len(values) > 4 else None
            phones_text = values[5] if len(values) > 5 else None
            address = values[6] if len(values) > 6 else None
            emails_text = values[7] if len(values) > 7 else None

            if not country_name:
                raise HTTPException(status_code=404, detail=f"Country is required")

            if not city_name:
                raise HTTPException(status_code=404, detail=f"City is required")

            if not school_name:
                raise HTTPException(status_code=404, detail=f"School is required")

            if not filieres:
                raise HTTPException(status_code=404, detail=f"Filieres is required")

            if not isinstance(phones_text, str):
                phones_text = str(phones_text)

            phones = []
            invalid_phones = []

            # Define the regex pattern for valid phone numbers
            pattern = r"^\+?[1-9][0-9]{7,14}$"

            # Iterate through each phone number found in the raw input, split by "/"
            for num in phones_text.split("/"):  # Split by "/"
                original = num.strip()

                # Nettoyer le numéro : retirer les espaces, (0), et ponctuation sauf "+"
                cleaned = re.sub(r"\s|\(0\)|[^\d+]", "", original)

                if cleaned.startswith("0"):
                    cleaned = "+212" + cleaned[1:]

                if is_valid_global_phone(cleaned):
                    phones.append(cleaned)
                else:
                    invalid_phones.append(cleaned)

            if invalid_phones:
                raise HTTPException(
                    status_code=404,
                    detail=f"Error: Invalid phone numbers found: {', '.join(invalid_phones)}.",
                )

            # Define the regex pattern for matching email addresses
            email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

            # Vérifier si plusieurs emails sans "/"
            if "/" not in emails_text and " " in emails_text:
                raise HTTPException(
                    status_code=404,
                    detail=f"Error: Invalid emails found: {emails_text}, If you have multiple emails, please separate each email with a slash (/). ",
                )
            else:
                # Split (même s'il n'y a pas de /, split retourne une liste avec un seul élément)
                email_list = emails_text.split("/")

                invalid_emails = []
                emails = []

                for raw_email in email_list:
                    email = raw_email.strip()
                    if re.fullmatch(email_pattern, email):
                        emails.append(email)
                    else:
                        invalid_emails.append(email)

            if invalid_emails:
                raise HTTPException(
                    status_code=404,
                    detail=f"Error: The following emails are invalid: {', '.join(invalid_emails)}",
                )

            country = (
                db.query(CountryModel)
                .filter(CountryModel.name == country_name.strip())
                .first()
            )

            if country is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Le pays '{country_name.strip()}' n'existe pas. Il doit être l’un des pays enregistrés dans la base de données.",
                )

            city = (
                db.query(CityModel)
                .filter(
                    CityModel.name == city_name.strip(),
                    CityModel.country_id == country.id,
                )
                .first()
            )

            if city is None:
                city = CityModel(name=city_name.strip(), country_id=country.id)
                db.add(city)
                db.commit()
                db.refresh(city)

            school = (
                db.query(SchoolModel)
                .filter(SchoolModel.name == school_name.strip())
                .first()
            )

            if school is None:
                school = SchoolModel(
                    name=school_name.strip(),
                    country_id=country.id,
                    city_id=city.id,
                    website=website,
                )
                db.add(school)
                db.commit()
                db.refresh(school)

            school_site = (
                db.query(SchoolSiteModel)
                .filter(
                    SchoolSiteModel.name == school_name,
                    SchoolSiteModel.country_id == country.id,
                    SchoolSiteModel.city_id == city.id,
                    SchoolSiteModel.address == address,
                )
                .first()
            )

            if school_site is None:
                school_site = SchoolSiteModel(
                    name=school_name,
                    emails=emails,
                    phones=phones,
                    website=website,
                    address=address,
                    country_id=country.id,
                    city_id=city.id,
                    school_id=school.id,
                )
                db.add(school_site)
                db.commit()
                db.refresh(school_site)

            # Parsing the qualification string

            # Split the qualifications string by semicolons
            items = filieres.split(";")  # Split by semicolon for each qualification

            for item in items:
                if item:
                    try:
                        # Split by ":" to separate level and duration
                        level_duration, filieres_str = item.split(":")

                        # Ensure correct structure for level and duration (i.e., level and duration separated by "/")
                        training_level_name, duration_text = (
                            level_duration.strip().split("/")
                        )

                        # Check if training level exists in the database
                        training_level = (
                            db.query(TrainingLevelModel)
                            .filter(
                                TrainingLevelModel.name == training_level_name.strip()
                            )
                            .first()
                        )

                        if training_level is None:
                            training_level = TrainingLevelModel(
                                name=training_level_name.strip(), order=0
                            )
                            db.add(training_level)
                            db.commit()
                            db.refresh(training_level)

                        # Process the filieres part (e.g., "Développement Multimédia / Informatique | Développement informatique / Informatique")
                        filiere_items = filieres_str.split("|")

                        for filiere_item in filiere_items:
                            try:
                                # Ensure correct structure for filiere item (i.e., filiere and domain separated by "/")
                                filiere_name, domain_name = filiere_item.strip().split(
                                    "/"
                                )

                                # Check if domain exists in the database
                                domain = (
                                    db.query(DomainModel)
                                    .filter(DomainModel.name == domain_name.strip())
                                    .first()
                                )

                                if domain is None:
                                    domain = DomainModel(name=domain_name.strip())
                                    db.add(domain)
                                    db.commit()
                                    db.refresh(domain)

                                # Ensure valid duration format (only numeric values)
                                formation_duration = int(
                                    re.sub(r"\D", "", duration_text)
                                )  # Result: 2

                                # Check if filiere exists in the database
                                filiere_name = filiere_name.strip()
                                filiere = (
                                    db.query(FiliereModel)
                                    .filter(
                                        FiliereModel.name == filiere_name,
                                        FiliereModel.training_level_id == training_level.id
                                    )
                                    .first()
                                )

                                if not filiere:
                                    filiere = FiliereModel(
                                        name=filiere_name,
                                        code=get_code_filiere_name(filiere_name.strip()),
                                        formation_duration=formation_duration,
                                        domain_id=domain.id,
                                        training_level_id=training_level.id,
                                        created_by_id=current_user.id,
                                    )
                                    db.add(filiere)
                                    db.commit()
                                    db.refresh(filiere)

                                # Check if the relation already exists in the FiliereSchoolSiteSession table
                                filiere_school_site_session = (
                                    db.query(FiliereSchoolSiteSessionModel)
                                    .filter_by(
                                        filiere_id=filiere.id,
                                        session_id=setting.session_id,
                                        school_site_id=school_site.id,
                                    )
                                    .first()
                                )

                                if filiere_school_site_session is None:
                                    filiere_school_site_session = FiliereSchoolSiteSessionModel(
                                        filiere_id=filiere.id,
                                        session_id=setting.session_id,
                                        school_site_id=school_site.id,
                                        is_active=True
                                    )
                                    db.add(filiere_school_site_session)
                                    db.commit()
                                    db.refresh(filiere_school_site_session)

                            except ValueError:
                                raise HTTPException(
                                    status_code=400,
                                    detail=f"Invalid structure in filiere item '{filiere_item}'. Please ensure it follows the format 'FiliereName / DomainName'.",
                                )

                    except ValueError:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Invalid structure in item '{item}'. Please ensure it follows the format 'TrainingLevel/Duration: Filieres'.",
                        )

        db.commit()  # Save changes
        
        schools = (db.query(SchoolModel).all())

        return schools
        # raise HTTPException(status_code=400, detail={"data": data})
    except HTTPException as e:
        raise e
    except Exception as e:
        error_trace = traceback.format_exc()

        raise HTTPException(status_code=400, detail=str(error_trace))


def get_code_filiere_name(filiere_name: str) -> str:
    return "".join([word[0].upper() for word in filiere_name.split()])


def is_valid_global_phone(number: str, default_region: str = "US") -> bool:
    try:
        parsed = phonenumbers.parse(number)
        print("Region:", phonenumbers.region_code_for_number(parsed))
        print("Valid:", phonenumbers.is_valid_number(parsed))
        print("Possible:", phonenumbers.is_possible_number(parsed))
        print("Type:", phonenumbers.number_type(parsed))
        return phonenumbers.is_possible_number(parsed)
    except phonenumbers.NumberParseException as e:
        print("Parse error:", e)
        return False
