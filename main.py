# main.py

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from app.utils.database import engine, Base
from app.utils.security import configure_security
from app.utils.middlewares import configure_middlewares
from app.utils.redis_config import configure_redis
from app.api.v1.endpoints.routers import api_v1_router
from app.utils.documentation import generate_openapi_for_version
from app.utils.pdf_generator import generate_api_pdf
from sqlalchemy.orm import configure_mappers
from app.utils.celery_config import celery_app
import os
from datetime import datetime

# Instanciation
app = FastAPI(
    debug=True,
    title="Campus Afrique API",
    description="API de gestion pour Campus Afrique - Documentation complète avec Swagger UI",
    version="1.0.0",
    docs_url="/docs",  # Activer Swagger UI
    redoc_url="/redoc",  # Garder /redoc actif
    openapi_url="/openapi.json",  # Garder /openapi.json actif
    generate_unique_id_function=lambda route: f"{route.tags[0]}-{route.name}" if route.tags else route.name
)

# 1. Sécurité, middlewares, Redis, Celery
configure_redis(app)
configure_security(app)
configure_middlewares(app)
celery = celery_app

# 2. Mappage SQLAlchemy & création des tables (avec gestion d'erreur)
try:
    configure_mappers()
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données connectée et tables créées")
except Exception as e:
    print(f"⚠️ Erreur de connexion à la base de données: {e}")
    print("🚀 Le serveur démarre sans connexion DB")

# 3. Inclusion du router v1 (une seule fois !)
app.include_router(api_v1_router, prefix="/api/v1")

# 4. Documentation personnalisée
# 
# # Schéma OpenAPI pour v1
# @app.get("/api/v1/openapi.json", include_in_schema=False)
# async def get_v1_openapi():
#     """Retourne le schéma OpenAPI pour l'API v1."""
#     return generate_openapi_for_version("/api/v1", app)
# 
# # Schéma OpenAPI pour v2
# @app.get("/api/v2/openapi.json", include_in_schema=False)
# async def get_v2_openapi():
#     return generate_openapi_for_version("/api/v2", app)
# 
# # Interface Swagger UI pour v1
# @app.get("/api/v1/docs", include_in_schema=False)
# async def get_v1_docs():
#     """Interface Swagger UI pour l'API v1."""
#     return get_swagger_ui_html(
#         openapi_url="/api/v1/openapi.json",
#         title="Campus Afrique API V1 - Documentation"
#     )
# 
# # Interface Swagger UI pour v2
# @app.get("/api/v2/docs", include_in_schema=False)
# async def get_v2_docs():
#     """Interface Swagger UI pour l'API v2."""
#     return get_swagger_ui_html(
#         openapi_url="/api/v2/openapi.json",
#         title="Campus Afrique API V2 - Documentation"
#     )
# 
# # ReDoc pour v1
# @app.get("/api/v1/redoc", include_in_schema=False)
# async def get_v1_redoc():
#     """Interface ReDoc pour l'API v1."""
#     return get_redoc_html(
#         openapi_url="/api/v1/openapi.json",
#         title="Campus Afrique API V1 - ReDoc"
#     )
# 
# # ReDoc pour v2
# @app.get("/api/v2/redoc", include_in_schema=False)
# async def get_v2_redoc():
#     """Interface ReDoc pour l'API v2."""
#     return get_redoc_html(
#         openapi_url="/api/v2/openapi.json",
#         title="Campus Afrique API V2 - ReDoc"
#     )
# 
# # Fonction pour enrichir le schéma OpenAPI avec les docstrings complètes
# def enrich_openapi_with_full_docstrings():
#     """Enrichir le schéma OpenAPI avec les docstrings complètes des fonctions."""
#     openapi_schema = app.openapi()
#     
#     # Parcourir toutes les routes de l'application
#     for route in app.routes:
#         if hasattr(route, 'endpoint') and hasattr(route, 'path'):
#             # Récupérer la docstring complète de la fonction
#             docstring = route.endpoint.__doc__
#             
#             if docstring and route.path in openapi_schema.get('paths', {}):
#                 # Nettoyer la docstring
#                 docstring = docstring.strip()
#                 
#                 # Trouver la méthode HTTP
#                 path_item = openapi_schema['paths'][route.path]
#                 for method in ['get', 'post', 'put', 'delete', 'patch', 'options', 'head']:
#                     if method in path_item:
#                         # Remplacer la description par la docstring complète
#                         path_item[method]['description'] = docstring
#     
#     return openapi_schema
# 
# 
# # Endpoint principal pour télécharger le PDF de la documentation complète
# @app.get("/docs/pdf", include_in_schema=False)
# async def download_complete_docs_pdf():
#     """
#     Télécharger la documentation API complète au format PDF.
#     
#     Cet endpoint génère et retourne la documentation OpenAPI complète
#     (identique à /docs) au format PDF pour téléchargement.
#     
#     Returns:
#         FileResponse: Fichier PDF de la documentation complète
#     """
#     try:
#         # Utiliser le schéma OpenAPI enrichi avec les docstrings complètes
#         openapi_schema = enrich_openapi_with_full_docstrings()
#         
#         # Créer le répertoire de documentation s'il n'existe pas
#         docs_dir = "/root/api_panafrica/docs"
#         os.makedirs(docs_dir, exist_ok=True)
#         
#         # Générer le PDF
#         pdf_filename = f"campus_afrique_api_complete_docs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
#         pdf_path = os.path.join(docs_dir, pdf_filename)
#         
#         generate_api_pdf(openapi_schema, pdf_path)
#         
#         return FileResponse(
#             path=pdf_path,
#             filename=pdf_filename,
#             media_type="application/pdf",
#             headers={
#                 "Content-Disposition": f"attachment; filename={pdf_filename}"
#             }
#         )
#     except Exception as e:
#         return JSONResponse(
#             status_code=500,
#             content={"error": f"Erreur lors de la génération du PDF: {str(e)}"}
#         )
# 
# # Alias pour compatibilité
# @app.get("/api/v1/docs/pdf", include_in_schema=False)
# async def download_v1_docs_pdf():
#     """Alias pour /docs/pdf - Télécharge la documentation complète."""
#     return await download_complete_docs_pdf()
# 
# @app.get("/api/v2/docs/pdf", include_in_schema=False)
# async def download_v2_docs_pdf():
#     """
#     Télécharger la documentation API v2 au format PDF.
#     
#     Cet endpoint génère et retourne la documentation OpenAPI
#     au format PDF pour téléchargement.
#     
#     Returns:
#         FileResponse: Fichier PDF de la documentation
#     """
#     try:
#         # Générer le schéma OpenAPI
#         openapi_schema = generate_openapi_for_version("/api/v2", app)
#         
#         # Créer le répertoire de documentation s'il n'existe pas
#         docs_dir = "/root/api_panafrica/docs"
#         os.makedirs(docs_dir, exist_ok=True)
#         
#         # Générer le PDF
#         pdf_filename = f"campus_afrique_api_v2_docs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
#         pdf_path = os.path.join(docs_dir, pdf_filename)
#         
#         generate_api_pdf(openapi_schema, pdf_path)
#         
#         return FileResponse(
#             path=pdf_path,
#             filename=pdf_filename,
#             media_type="application/pdf",
#             headers={
#                 "Content-Disposition": f"attachment; filename={pdf_filename}"
#             }
#         )
#     except Exception as e:
#         return JSONResponse(
#             status_code=500,
#             content={"error": f"Erreur lors de la génération du PDF: {str(e)}"}
#         )

# 5. Endpoint racine
@app.get("/")
async def read_root():
    return {"Hello": "Panafrica campus."}

# 6. Endpoint pour la documentation JSON complète
@app.get("/api-docs", tags=["Documentation"])
async def get_api_documentation():
    """
    Retourne la documentation complète de l'API au format JSON structuré.
    """
    return {
        "api": "Campus Afrique API",
        "version": "1.0.0",
        "description": "API de gestion pour Campus Afrique - 100% Publique",
        "base_url": "http://localhost:8000",
        "authentication": "Désactivée - Accès public",
        "endpoints": {
            "schools": {
                "url": "/api/v1/schools/",
                "methods": ["GET", "POST"],
                "description": "Gestion des écoles",
                "endpoints": {
                    "list": "/api/v1/schools/",
                    "all": "/api/v1/schools/all",
                    "by_country": "/api/v1/schools/by_country",
                    "detail": "/api/v1/schools/{id}"
                }
            },
            "students": {
                "url": "/api/v1/students/",
                "methods": ["GET", "POST"],
                "description": "Gestion des étudiants",
                "endpoints": {
                    "list": "/api/v1/students/",
                    "register": "/api/v1/auth/student-register",
                    "detail": "/api/v1/students/{id}"
                }
            },
            "countries": {
                "url": "/api/v1/countries/",
                "methods": ["GET"],
                "description": "Liste des pays"
            },
            "cities": {
                "url": "/api/v1/cities/",
                "methods": ["GET"],
                "description": "Liste des villes",
                "endpoints": {
                    "list": "/api/v1/cities/",
                    "search": "/api/v1/cities/search"
                }
            },
            "domains": {
                "url": "/api/v1/domains/",
                "methods": ["GET"],
                "description": "Domaines d'études"
            },
            "filieres": {
                "url": "/api/v1/filieres/",
                "methods": ["GET"],
                "description": "Filières d'études"
            },
            "education_levels": {
                "url": "/api/v1/education_levels/",
                "methods": ["GET"],
                "description": "Niveaux d'éducation"
            }
        },
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_json": "/openapi.json",
            "api_docs": "/api-docs"
        },
        "status": "Actif - 100% Public",
        "database": "Mock Data (Base de données non connectée)"
    }
