from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from jose import JWTError, jwt
from app.utils.config import Settings, settings
from starlette.responses import JSONResponse
import logging
import traceback
import os
import re
from typing import List, Dict, Optional
from functools import lru_cache

logger = logging.getLogger(__name__)

@lru_cache()
def load_public_key() -> str:
    """Charge la clé publique depuis le fichier spécifié dans les paramètres.
    Utilise lru_cache pour éviter de relire le fichier à chaque requête."""
    try:
        with open(settings.PUBLIC_KEY_PATH, "r") as f:
            return f.read()
    except FileNotFoundError:
        logger.critical(f"Fichier de clé publique introuvable: {settings.PUBLIC_KEY_PATH}")
        raise RuntimeError(f"Fichier de clé publique introuvable: {settings.PUBLIC_KEY_PATH}")
    except Exception as e:
        logger.critical(f"Erreur lors du chargement de la clé publique: {e}")
        raise RuntimeError(f"Erreur lors du chargement de la clé publique: {e}")

# Désactiver l'authentification - Toutes les URLs sont publiques
excluded_urls = [
    "*",  # Toutes les URLs sont exclues de l'authentification
]

# URL exclues avec méthode autorisée (désactivé car toutes les URLs sont publiques)
excluded_urls_with_methods = {}


def normalize_path(path: str) -> str:
    """Convertit les paramètres dynamiques d'un chemin en expression régulière.
    
    Args:
        path: Le chemin URL à normaliser
        
    Returns:
        Le chemin normalisé avec les paramètres dynamiques remplacés par [^/]+
    """
    # Escape les caractères spéciaux des regex dans le chemin avant de remplacer les paramètres
    escaped_path = re.escape(path)
    # Remplace les parties {param} par un pattern qui capture tout sauf les slashes
    return re.sub(r'\\\{[^\\\}]+\\\}', '[^/]+', escaped_path)


# Compilation préalable des expressions régulières pour optimiser les performances
compiled_patterns = {normalize_path(pattern): re.compile(f"^{normalize_path(pattern)}$") 
                     for pattern in excluded_urls_with_methods.keys()}

def build_response(status_code: int, message: str) -> JSONResponse:
    """Génère une réponse JSON standard.
    
    Args:
        status_code: Code HTTP de la réponse
        message: Message d'erreur à inclure
        
    Returns:
        Une JSONResponse formatée
    """
    return JSONResponse(
        status_code=status_code,
        content={"detail": message}
    )

def is_path_excluded(path: str, method: str) -> bool:
    """Vérifie si le chemin est exclu de l'authentification.
    
    Args:
        path: Le chemin de la requête
        method: La méthode HTTP
        
    Returns:
        True si le chemin est exclu, False sinon
    """
    # Désactiver l'authentification - TOUS les chemins sont exclus
    return True

def extract_token(request: Request) -> Optional[str]:
    """Extrait le token d'authentification de la requête.
    
    Args:
        request: L'objet Request de FastAPI
        
    Returns:
        Le token s'il existe, None sinon
    """
    auth_header = request.headers.get("Authorization", "")
    
    if auth_header.startswith("Bearer "):
        return auth_header.replace("Bearer ", "")
        
    return request.query_params.get("token")

def configure_middlewares(app: FastAPI):
    """
    Configure les middlewares globaux de l'application :
    - CORS
    - Journalisation des requêtes
    - Authentification JWT
    - Gestion centralisée des erreurs (exécuté en dernier)
    
    Args:
        app: L'instance FastAPI
    """
    # Configuration CORS - utiliser le middleware intégré à FastAPI
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS.split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    print("CORS configured")
    # Noter que FastAPI exécute les middlewares dans l'ordre inverse de leur enregistrement
    # Donc le premier déclaré sera le dernier exécuté
    
    # Middleware de journalisation des requêtes (sera exécuté en second)
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        logger.info(f"Requête entrante: {request.method} {request.url.path}")
        response = await call_next(request)
        logger.info(f"Réponse envoyée: {response.status_code}")
        return response
    
    # Middleware d'authentification JWT (sera exécuté en premier)
    @app.middleware("http")
    async def jwt_auth_middleware(request: Request, call_next):
        path, method = request.url.path, request.method
        
        # Ignorer la vérification pour OPTIONS ou chemins exclus
        if method == "OPTIONS" or is_path_excluded(path, method):
            return await call_next(request)
        
        # Extraction et validation du token
        token = extract_token(request)
        if not token:
            logger.warning(f"Token d'authentification manquant: {request.url.path}")
            return build_response(status.HTTP_401_UNAUTHORIZED, "Token d'authentification manquant")
        
        try:
            # Lazy loading de la clé publique (chargée seulement à la première utilisation)
            public_key = load_public_key()
            payload = jwt.decode(token, public_key, algorithms=[settings.ALGORITHM])
            request.state.user_id = payload.get("sub")
            logger.debug(f"Utilisateur authentifié: {request.state.user_id}")
        except JWTError as e:
            logger.warning(f"Token d'authentification invalide: {e}")
            return build_response(status.HTTP_401_UNAUTHORIZED, "Token d'authentification invalide")
        except Exception as e:
            logger.error(f"Erreur inattendue lors de la validation du token: {e}")
            return build_response(status.HTTP_500_INTERNAL_SERVER_ERROR, "Erreur lors de la validation du token")
        
        return await call_next(request)
    
    @app.middleware("http")
    async def add_cors_headers(request: Request, call_next):
        response: Response = await call_next(request)
    
        origin = request.headers.get("origin")
        if origin in settings.CORS_ORIGINS.split(","):
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
    
        return response


    # Middleware de journalisation des requêtes
#     @app.middleware("http")
#     async def log_requests(request: Request, call_next):
#         logger.info(f"Requête entrante: {request.method} {request.url}")
#         try:
#             response = await call_next(request)
#         except Exception as e:
#             logger.error(f"Erreur lors de la requête {request.url}: {e}")
#             logger.error(traceback.format_exc())
#             raise
#         logger.info(f"Réponse envoyée: {response.status_code}")
#         return response

    # Middleware de gestion des erreurs
    @app.middleware("http")
    async def error_handling_middleware(request: Request, call_next):
        try:
            return await call_next(request)
        except HTTPException as exc:
            logger.error(f"Erreur HTTP à {request.url}: {exc.detail}")
            return build_response(exc.status_code, exc.detail)
        except Exception as e:
            logger.error(f"Erreur serveur non gérée à {request.url}: {str(e)}")
            logger.error(traceback.format_exc())
            return build_response(
                status.HTTP_500_INTERNAL_SERVER_ERROR, 
                "Une erreur inattendue est survenue"
            )
