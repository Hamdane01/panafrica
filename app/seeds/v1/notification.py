from sqlalchemy.orm import Session
from app.models.v1 import Notification  # adapte au chemin réel
import re

def migrate_notifications(db: Session):
    notifications = db.query(Notification).filter(Notification.variables == None).all()

    for notif in notifications:
        if "has viewed certificate" in notif.message:
            parts = notif.message.split(" ")
            first_name = parts[1]
            last_name = parts[2]
            cert_title = " ".join(parts[6:])

            notif.title = "certificate_read_title"
            notif.message = "certificate_read_message"
            notif.variables = {
                "first_name": first_name,
                "last_name": last_name,
                "certificate_title": cert_title
            }
        elif "document is validated" in notif.message:
           
            start = notif.message.find("“") + 1
            end = notif.message.find("”")
            document_name = notif.message[start:end]
            notif.variables = {"document_name": document_name}
            notif.title = "document_validation_title"
            notif.message = "document_validated_message"
        elif "document is invalidated" in notif.message:
           
            start = notif.message.find("“") + 1
            end = notif.message.find("”")
            document_name = notif.message[start:end]
            notif.variables = {"document_name": document_name}
            notif.title = "document_validation_title"
            notif.message = "document_invalidated_message"
        elif "Application for registration of student" in notif.message and "is deleted" in notif.message:
            student_match = re.search(r"student '(.+?) (.+?)'", notif.message)
            level_match = re.search(r"as a “(.+?)”", notif.message)
            filiere_match = re.search(r"in the “(.+?)”", notif.message)
            # site_match = re.search(r"school site .*?'(.+?)'", notif.message)

            if not all([student_match, level_match, filiere_match]):
                print(f"[registration] notif {notif.id} skipped: extraction failed")
                continue

            notif.title = "registration_deleted_title"
            notif.message = "registration_deleted_message"
            notif.variables = {
                "first_name": student_match.group(1),
                "last_name": student_match.group(2),
                "training_level": level_match.group(1),
                "filiere_name": filiere_match.group(1),
                # "school_site": site_match.group(1)
            }
        elif "Your Application for registration" in notif.message and "is deleted" in notif.message:
            training_level_match = re.search(r"as a “(.+?)”", notif.message)
            filiere_name_match = re.search(r"in the “(.+?)” filiere", notif.message)
            school_site_match = re.search(r"in the '(.+?)' school", notif.message)

            if not all([training_level_match, filiere_name_match, school_site_match]):
                print(f"[WARN] Notification ID {notif.id} skipped: pattern not matched")
                continue

            training_level = training_level_match.group(1)
            filiere_name = filiere_name_match.group(1)
            school_site = school_site_match.group(1)

            notif.title = "registration_deleted_title"
            notif.message = "student_registration_deleted_message"
            notif.variables = {
                "training_level": training_level,
                "filiere_name": filiere_name,
                "school_site": school_site
            }
        elif "Application for registration of student" in notif.message and (
            "is validated" in notif.message
            or "is invalidated" in notif.message
            or "is accepted" in notif.message
            or "is rejected" in notif.message
            or "is added to waiting list" in notif.message
        ):
            
            student = re.search(r"student '(.+?) (.+?)'", notif.message)
            level = re.search(r"as a “(.+?)”", notif.message)
            filiere = re.search(r"in the “(.+?)” filiere", notif.message)
            site = re.search(r"in the '(.+?)' school site", notif.message)

            if not all([student, level, filiere, site]):
                continue
            
            # Identifier le message
            if "is validated" in notif.message:
                message_key = "registration_validated_message"
            elif "is invalidated" in notif.message:
                message_key = "registration_invalidated_message"
            elif "is accepted" in notif.message:
                message_key = "registration_accepted_message"
            elif "is rejected" in notif.message:
                message_key = "registration_rejected_message"
            elif "waiting list" in notif.message:
                message_key = "registration_waitlisted_message"
            else:
                continue
            
            notif.title = "registration_status_changed_title"
            notif.message = message_key
            notif.variables = {
                "first_name": student.group(1),
                "last_name": student.group(2),
                "training_level": level.group(1),
                "filiere_name": filiere.group(1),
                "school_site": site.group(1)
            }
            
        elif notif.message.startswith("Your Application for registration") and (
            "validated" in notif.message or "invalidated" in notif.message or "accepted" in notif.message or
            "rejected" in notif.message or "waiting list" in notif.message
        ):
            l = re.search(r"as a “(.+?)”", notif.message)
            f = re.search(r"in the “(.+?)” filiere", notif.message)
            site = re.search(r"in the '(.+?)' school", notif.message)
            if l and f and site:
                notif.title = "registration_status_changed_title"
                if "validated" in notif.message:
                    key = "your_registration_validated_message"
                elif "invalidated" in notif.message:
                    key = "your_registration_invalidated_message"
                elif "accepted" in notif.message:
                    key = "your_registration_accepted_message"
                elif "rejected" in notif.message:
                    key = "your_registration_rejected_message"
                elif "waiting list" in notif.message:
                    key = "your_registration_waitlisted_message"
                else:
                    continue
                notif.message = key
                notif.variables = {
                    "training_level": l.group(1),
                    "filiere_name": f.group(1),
                    "school_site": site.group(1)
                }
        elif notif.message.startswith("The student") and "as his final choice" in notif.message:
            student_match = re.search(r"The student (.+?) (.+?) chose", notif.message)
            filiere_match = re.search(r"chose the “(.+?)” Filiere", notif.message)
            site_match = re.search(r"in the '(.+?)' school site", notif.message)

            if student_match and filiere_match and site_match:
                notif.title = "registration_final_choice_title"
                notif.message = "registration_final_choice_message"
                notif.variables = {
                    "first_name": student_match.group(1),
                    "last_name": student_match.group(2),
                    "filiere_name": filiere_match.group(1),
                    "school_site": site_match.group(1)
                }
                continue
        elif notif.message.startswith("Your final choice of registration") and "has been canceled" in notif.message:
        
            level = re.search(r"as a '(.+?)'", notif.message)
            filiere = re.search(r"in the '(.+?)' filiere", notif.message)
            site = re.search(r"at the '(.+?)' school site", notif.message)
            if level and filiere and site:
                notif.title = "registration_final_choice_canceled_title"
                notif.message = "registration_final_choice_canceled_message"
                notif.variables = {
                    "training_level": level.group(1),
                    "filiere_name": filiere.group(1),
                    "school_site": site.group(1)
                }
                
        elif notif.message.startswith("The registration of the student") and "school site" in notif.message:
            s = re.search(r"The registration of the student (.+?) (.+?) as", notif.message)
            l = re.search(r"as a “(.+?)”", notif.message)
            f = re.search(r"in “(.+?)” filiere", notif.message)
            site = re.search(r"in the '(.+?)' school site", notif.message)
            if s and l and f and site:
                notif.title = "registration_confirmation_title"
                notif.message = (
                    "registration_enrolled_message" if "is confirmed" in notif.message else
                    "registration_rejected_registration_message"
                )
                notif.variables = {
                    "first_name": s.group(1),
                    "last_name": s.group(2),
                    "training_level": l.group(1),
                    "filiere_name": f.group(1),
                    "school_site": site.group(1)
                }
                continue
            
        elif notif.message.startswith("Your registration as a") and "school site" in notif.message:
            l = re.search(r"as a “(.+?)”", notif.message)
            f = re.search(r"in the “(.+?)” filiere", notif.message)
            site = re.search(r"in the '(.+?)' school site", notif.message)

            if l and f and site:
                notif.title = "registration_confirmation_title"
                notif.message = (
                    "your_registration_enrolled_message" if "is confirmed" in notif.message
                    else "your_registration_rejected_registration_message"
                )
                notif.variables = {
                    "training_level": l.group(1),
                    "filiere_name": f.group(1),
                    "school_site": site.group(1)
                }
        elif notif.message.startswith("The registration of the student") and "school site" in notif.message:
            s = re.search(r"The registration of the student (.+?) (.+?) as", notif.message)
            l = re.search(r"as a “(.+?)”", notif.message)
            f = re.search(r"in “(.+?)” filiere", notif.message)
            site = re.search(r"in the '(.+?)' school site", notif.message)

            if s and l and f and site:
                notif.title = "registration_confirmation_title"
                notif.message = (
                    "registration_approved_message" if "is approved" in notif.message
                    else "registration_rejected_registration_message"
                )
                notif.variables = {
                    "first_name": s.group(1),
                    "last_name": s.group(2),
                    "training_level": l.group(1),
                    "filiere_name": f.group(1),
                    "school_site": site.group(1)
                }
                continue
        elif notif.message.startswith("Your registration as a") and "school site" in notif.message:
            level = re.search(r"as a “(.+?)”", notif.message)
            filiere = re.search(r"in the “(.+?)” filiere", notif.message)
            site = re.search(r"in the '(.+?)' school site", notif.message)

            if level and filiere and site:
                notif.title = "registration_confirmation_title"
                notif.message = (
                    "your_registration_approved_message" if "is approved" in notif.message
                    else "your_registration_rejected_registration_message"
                )
                notif.variables = {
                    "training_level": level.group(1),
                    "filiere_name": filiere.group(1),
                    "school_site": site.group(1)
                }
                continue
        else:
            continue
    db.commit()
    

# if __name__ == "__main__":
#     db = SessionLocal()
#     migrate_notifications(db)
#     db.close()
