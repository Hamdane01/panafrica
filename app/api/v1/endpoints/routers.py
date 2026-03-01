from fastapi import APIRouter

from app.api.v1.endpoints import auth, review, users,schools, school_sites, roles, permissions, countries,cities,education_levels,training_levels,sessions,domains,\
    nationalities,documents_to_provide,students,settings,filieres,student_education_levels,student_documents_provided,access_conditions,\
    student_filieres,notifications,contact_messages, ratings,certificates,student_certificates,interviews, fees,payments,notification_settings,\
    galleries,website_images,requests,billing_info,currencies,diploma_types,motifs,statistic,school_admin_registration, filiere_school_site_sessions,\
    favorite_filter, setup, permissions_category, information_requests, student_responses, template_letter, default_template_letter, legal_documents, background_availability,\
    review, student_enrollment, contact
   # , actions_history


api_v1_router = APIRouter()

api_v1_router.include_router(auth.router, tags=["auth"])
api_v1_router.include_router(users.router, tags=["users"])
api_v1_router.include_router(billing_info.router, tags=["billing"])
api_v1_router.include_router(school_sites.router, tags=["school_sites"])
api_v1_router.include_router(schools.router, tags=["schools"])
api_v1_router.include_router(roles.router, tags=["roles"])
api_v1_router.include_router(permissions.router, tags=["permissions"])
api_v1_router.include_router(countries.router, tags=["countries"])
api_v1_router.include_router(currencies.router, tags=["currencies"])
api_v1_router.include_router(cities.router, tags=["cities"])
api_v1_router.include_router(education_levels.router, tags=["education_levels"])
api_v1_router.include_router(training_levels.router, tags=["training_levels"])
api_v1_router.include_router(sessions.router, tags=["sessions"])
api_v1_router.include_router(domains.router, tags=["domains"])

api_v1_router.include_router(diploma_types.router, tags=["diploma_types"])

api_v1_router.include_router(motifs.router, tags=["motifs"])

api_v1_router.include_router(nationalities.router, tags=["nationalities"])
api_v1_router.include_router(documents_to_provide.router, tags=["documents_to_provide"])
api_v1_router.include_router(students.router, tags=["students"])
api_v1_router.include_router(settings.router, tags=["settings"])
api_v1_router.include_router(filieres.router, tags=["filieres"])
api_v1_router.include_router(student_education_levels.router, tags=["student_education_levels"])
api_v1_router.include_router(student_documents_provided.router, tags=["student_documents_provided"])
api_v1_router.include_router(access_conditions.router, tags=["access_conditions"])
api_v1_router.include_router(student_filieres.router, tags=["student_filieres"])
api_v1_router.include_router(notifications.router, tags=["notifications"])
api_v1_router.include_router(notification_settings.router, tags=["notification_settings"])
api_v1_router.include_router(contact_messages.router, tags=["contact_messages"])
api_v1_router.include_router(ratings.router, tags=["ratings"])
api_v1_router.include_router(certificates.router, tags=["certificates"])
api_v1_router.include_router(student_certificates.router, tags=["student_certificates"])
api_v1_router.include_router(interviews.router, tags=["interviews"])
api_v1_router.include_router(fees.router, tags=["fees"])
api_v1_router.include_router(payments.router, tags=["payments"])
# api_v1_router.include_router(statistics.router, tags=["statistics"])
api_v1_router.include_router(galleries.router, tags=["galleries"])
api_v1_router.include_router(website_images.router, tags=["website_images"])
api_v1_router.include_router(requests.router, tags=["requests"])
api_v1_router.include_router(filiere_school_site_sessions.router, tags=["filiere_school_site_sessions"])
api_v1_router.include_router(school_admin_registration.router, tags=["school_admin_registration"])
api_v1_router.include_router(favorite_filter.router, tags=["favorite_filter"])
api_v1_router.include_router(setup.router, tags=["setup"])
api_v1_router.include_router(permissions_category.router, tags=["permissions_category"])


api_v1_router.include_router(information_requests.router, tags=["information_requests"])
api_v1_router.include_router(student_responses.router, tags=["student_responses"])

api_v1_router.include_router(template_letter.router, tags=["template_letter"])
api_v1_router.include_router(default_template_letter.router, tags=["default_template_letter"])

api_v1_router.include_router(legal_documents.router, tags=["legal_documents"])
api_v1_router.include_router(statistic.router, tags=["statistics"])
api_v1_router.include_router(background_availability.router, tags=["background_availability"])
# api_v1_router.include_router(actions_history.router, tags=["actions_history"])
api_v1_router.include_router(review.router, tags=["reviews"])
api_v1_router.include_router(student_enrollment.router, tags=["student_enrollment"])
api_v1_router.include_router(contact.router, tags=["contact"])

