from sqlalchemy.orm import Session
from app.models.v1.school_site import SchoolSite, Language

def seed_school_sites_all(db: Session):
    sites_data = [
        # Faculty of Sciences, University Mohammed V (Rabat)
        {
            "id": 1,
            "name": "Faculty of Sciences, University Mohammed V",
            "emails": ["contact@fs.um5.ac.ma"],
            "phones": ["+212522000001"],
            "website": "www.fs.um5.ac.ma",
            "signature": None,
            "address": "Rabat, Morocco",
            "description": "Faculty of Sciences at University Mohammed V, offering programs in biology, chemistry, physics and mathematics.",
            "language": Language.french,
            "custom_language": None,
            "education_system": Language.french,
            "custom_education_system": None,
            "services_offered": ["library", "laboratories", "research centers"],
            "average_tuition_fee": 3000.00,
            "facilities": "Modern labs, library, study spaces",
            "is_active": True,
            "country_id": 37,    # Morocco
            "city_id": 2316,     # Rabat (à ajuster)
            "school_id": 1,      # University Mohammed V (school id = 1)
        },
        # Faculty of Engineering, University Hassan II (Casablanca)
        {
            "id": 2,
            "name": "Faculty of Engineering, University Hassan II",
            "emails": ["contact@eng.uh2.ac.ma"],
            "phones": ["+212522000001"],
            "website": "www.eng.uh2.ac.ma",
            "signature": None,
            "address": "Casablanca, Morocco",
            "description": "Faculty of Engineering at University Hassan II, offering comprehensive engineering courses and research opportunities.",
            "language": Language.french,
            "custom_language": None,
            "education_system": Language.french,
            "custom_education_system": None,
            "services_offered": ["labs", "library", "innovation centers"],
            "average_tuition_fee": 3500.00,
            "facilities": "State-of-the-art labs, modern lecture halls",
            "is_active": True,
            "country_id": 37,
            "city_id": 2244,     # Casablanca (à ajuster)
            "school_id": 2,      # University Hassan II (school id = 2)
        },
        # Faculty of Science, University Hassan I (Settat)
        {
            "id": 3,
            "name": "Faculty of Science, University Hassan I",
            "emails": ["contact@science.uh1.ac.ma"],
            "phones": ["+212522000001"],
            "website": "www.science.uh1.ac.ma",
            "signature": None,
            "address": "Settat, Morocco",
            "description": "Faculty of Science at University Hassan I, offering programs in natural sciences with modern research facilities.",
            "language": Language.french,
            "custom_language": None,
            "education_system": Language.french,
            "custom_education_system": None,
            "services_offered": ["library", "labs", "seminar rooms"],
            "average_tuition_fee": 3200.00,
            "facilities": "Modern laboratories, research centers",
            "is_active": True,
            "country_id": 37,
            "city_id": 2252,     # Settat (à ajuster)
            "school_id": 3,      # University Hassan I (school id = 3)
        },
        # Faculty of Sciences Semlalia, University Cadi Ayyad (Marrakech)
        {
            "id": 4,
            "name": "Faculty of Sciences Semlalia, University Cadi Ayyad",
            "emails": ["contact@fssem.uca.ma"],
            "phones": ["+212522000001"],
            "website": "www.fssem.uca.ma",
            "signature": None,
            "address": "Marrakech, Morocco",
            "description": "Faculty of Sciences Semlalia at University Cadi Ayyad, renowned for its research and excellence in science and technology.",
            "language": Language.french,
            "custom_language": None,
            "education_system": Language.french,
            "custom_education_system": None,
            "services_offered": ["library", "labs", "research centers"],
            "average_tuition_fee": 3300.00,
            "facilities": "Modern laboratories, library, innovation hub",
            "is_active": True,
            "country_id": 37,
            "city_id": 2393,     # Marrakech (à ajuster)
            "school_id": 4,      # University Cadi Ayyad (school id = 4)
        },
        # Faculty of Sciences, University Ibn Tofail (Kenitra)
        {
            "id": 5,
            "name": "Faculty of Sciences, University Ibn Tofail",
            "emails": ["contact@science.uit.ac.ma"],
            "phones": ["+212522000001"],
            "website": "www.science.uit.ac.ma",
            "signature": None,
            "address": "Kenitra, Morocco",
            "description": "Faculty of Sciences at University Ibn Tofail, offering diverse programs in natural sciences and technology.",
            "language": Language.french,
            "custom_language": None,
            "education_system": Language.french,
            "custom_education_system": None,
            "services_offered": ["labs", "library", "research centers"],
            "average_tuition_fee": 3400.00,
            "facilities": "Modern labs, library, study areas",
            "is_active": True,
            "country_id": 37,
            "city_id": 2311,     # Kenitra (à ajuster)
            "school_id": 5,      # University Ibn Tofail (school id = 5)
        },
    ]
    
    for site in sites_data:
        existing = db.query(SchoolSite).filter(SchoolSite.id == site["id"]).first()
        if not existing:
            db.add(SchoolSite(**site))
    db.commit()
