# app/utils/recaptcha_verifier.py

import httpx
from typing import Optional, Dict, Any
from pydantic import BaseModel
from fastapi import HTTPException, Depends, Request
from app.utils.config import settings 
import logging

logger = logging.getLogger(__name__)

class RecaptchaConfig:
    """Configuration reCAPTCHA basée sur vos settings"""
    SECRET_KEY = settings.RECAPTCHA_SECRET_KEY
    SITE_KEY = settings.RECAPTCHA_SITE_KEY
    VERIFY_URL = 'https://www.google.com/recaptcha/api/siteverify'
    DEV_MODE = settings.IS_DEVELOPMENT
    TIMEOUT = settings.RECAPTCHA_TIMEOUT
    MIN_SCORE = settings.RECAPTCHA_MIN_SCORE
    SKIP_IN_DEV = settings.RECAPTCHA_SKIP_IN_DEV

class RecaptchaResponse(BaseModel):
    """Modèle de réponse reCAPTCHA"""
    success: bool
    challenge_ts: Optional[str] = None
    hostname: Optional[str] = None
    error_codes: Optional[list] = None
    score: Optional[float] = None
    action: Optional[str] = None

class RecaptchaVerification(BaseModel):
    """Résultat formaté de la vérification"""
    is_valid: bool
    score: Optional[float] = None
    errors: list = []
    message: str
    meets_score_threshold: bool = True
    details: Dict[str, Any] = {}

def simulate_recaptcha_verification(token: str) -> RecaptchaResponse:
    """
    Simule une vérification reCAPTCHA en mode développement
    
    Args:
        token: Token reCAPTCHA du frontend
        
    Returns:
        RecaptchaResponse: Résultat simulé
    """
    if not token:
        return RecaptchaResponse(
            success=False,
            error_codes=['missing-input-response']
        )
    
    if token == 'invalid-token':
        return RecaptchaResponse(
            success=False,
            error_codes=['invalid-input-response']
        )
    
    if token == 'expired-token':
        return RecaptchaResponse(
            success=False,
            error_codes=['timeout-or-duplicate']
        )
    
    if token == 'low-score':
        return RecaptchaResponse(
            success=True,
            score=0.3,
            challenge_ts='2025-06-27T10:00:00Z',
            hostname='localhost'
        )
    
    # Par défaut, simule un succès
    return RecaptchaResponse(
        success=True,
        score=0.9,
        challenge_ts='2025-06-27T10:00:00Z',
        hostname='localhost'
    )

async def verify_recaptcha_token(token: str, remote_ip: Optional[str] = None) -> RecaptchaResponse:
    """
    Vérifie un token reCAPTCHA auprès de Google
    
    Args:
        token: Token reCAPTCHA reçu du frontend
        remote_ip: IP du client (optionnel)
        
    Returns:
        RecaptchaResponse: Résultat de la vérification
    """
    try:
        # En mode développement, utilise la simulation
        # if RecaptchaConfig.DEV_MODE:
        #     logger.info("🔧 Mode développement - Simulation reCAPTCHA")
        #     return simulate_recaptcha_verification(token)
        
        # Vérification réelle avec l'API Google
        data = {
            'secret': RecaptchaConfig.SECRET_KEY,
            'response': token
        }
        if remote_ip:
            data['remoteip'] = remote_ip
        
        async with httpx.AsyncClient(timeout=RecaptchaConfig.TIMEOUT) as client:
            response = await client.post(
                RecaptchaConfig.VERIFY_URL,
                data=data
            )
            response.raise_for_status()
            result = response.json()
        
        print(result)
        return RecaptchaResponse(
            success=result.get('success', False),
            challenge_ts=result.get('challenge_ts'),
            hostname=result.get('hostname'),
            error_codes=result.get('error-codes', []),
            score=result.get('score'),
            action=result.get('action')
        )
        
    except Exception as error:
        logger.error(f"Erreur lors de la vérification reCAPTCHA: {error}")
        return RecaptchaResponse(
            success=False,
            error_codes=['network-error']
        )

async def verify_challenge(
    token: str, 
    min_score: Optional[float] = None, 
    client_ip: Optional[str] = None
) -> RecaptchaVerification:
    """
    Fonction utilitaire pour vérifier manuellement un challenge
    
    Args:
        token: Token reCAPTCHA
        min_score: Score minimum requis (utilise settings par défaut si None)
        client_ip: IP du client
        
    Returns:
        RecaptchaVerification: Résultat formaté
    """
    if min_score is None:
        min_score = RecaptchaConfig.MIN_SCORE
    
    result = await verify_recaptcha_token(token, client_ip)
    
    meets_threshold = True
    if result.score is not None:
        meets_threshold = result.score >= min_score
    
    error_message = "Vérification échouée"
    if result.error_codes:
        error_mapping = {
            'missing-input-secret': 'Configuration serveur incorrecte',
            'invalid-input-secret': 'Clé secrète invalide',
            'missing-input-response': 'Token reCAPTCHA manquant',
            'invalid-input-response': 'Token reCAPTCHA invalide',
            'bad-request': 'Requête malformée',
            'timeout-or-duplicate': 'Token expiré ou déjà utilisé',
            'network-error': 'Erreur de réseau'
        }
        error_message = error_mapping.get(result.error_codes[0], error_message)
    
    return RecaptchaVerification(
        is_valid=result.success,
        score=result.score,
        errors=result.error_codes or [],
        message="Challenge vérifié avec succès" if result.success else error_message,
        meets_score_threshold=meets_threshold,
        details={
            'timestamp': result.challenge_ts,
            'hostname': result.hostname,
            'action': result.action,
            'min_score_required': min_score
        }
    )

class RecaptchaMiddleware:
    """Middleware/Dependency pour vérifier reCAPTCHA"""
    
    def __init__(
        self,
        token_field: str = 'recaptcha_token',
        min_score: Optional[float] = None,
        skip_in_dev: Optional[bool] = None,
        header_name: str = 'X-Recaptcha-Token'
    ):
        self.token_field = token_field
        self.min_score = min_score or RecaptchaConfig.MIN_SCORE
        self.skip_in_dev = skip_in_dev if skip_in_dev is not None else RecaptchaConfig.SKIP_IN_DEV
        self.header_name = header_name
    
    async def __call__(self, request: Request) -> RecaptchaVerification:
        """
        Dependency FastAPI pour vérifier reCAPTCHA
        
        Args:
            request: Requête FastAPI
            
        Returns:
            RecaptchaVerification: Résultat de la vérification
            
        Raises:
            HTTPException: Si la vérification échoue
        """
        # Skip en développement si configuré
        if self.skip_in_dev and RecaptchaConfig.DEV_MODE:
            logger.warning("⚠️ reCAPTCHA ignoré en mode développement")
            return RecaptchaVerification(
                is_valid=True,
                message="Ignoré en mode développement",
                details={"environment": settings.NODE_ENV}
            )
        
        # Récupération du token
        token = None
        
        # 1. Essayer dans les headers
        token = request.headers.get(self.header_name)
        
        # 2. Essayer dans le body (si JSON)
        if not token:
            try:
                body = await request.json()
                token = body.get(self.token_field)
            except:
                pass
        
        # 3. Essayer dans les query params
        if not token:
            token = request.query_params.get(self.token_field)
        
        if not token:
            raise HTTPException(
                status_code=400,
                detail={
                    'success': False,
                    'message': 'Token reCAPTCHA requis',
                    'code': 'RECAPTCHA_TOKEN_MISSING'
                }
            )
        
        # Vérification du token
        client_ip = request.client.host if request.client else None
        verification = await verify_challenge(token, self.min_score, client_ip)
        
        if not verification.is_valid:
            raise HTTPException(
                status_code=400,
                detail={
                    'success': False,
                    'message': verification.message,
                    'code': 'RECAPTCHA_VERIFICATION_FAILED',
                    'errors': verification.errors
                }
            )
        
        if not verification.meets_score_threshold:
            raise HTTPException(
                status_code=400,
                detail={
                    'success': False,
                    'message': f'Score reCAPTCHA trop faible: {verification.score}',
                    'code': 'RECAPTCHA_LOW_SCORE',
                    'score': verification.score,
                    'required_score': self.min_score
                }
            )
        
        return verification

# ================================
# 🎯 INSTANCES PRÊTES À UTILISER
# ================================

# Standard (utilise settings par défaut)
recaptcha_required = RecaptchaMiddleware()

# Strict pour actions sensibles
recaptcha_strict = RecaptchaMiddleware(min_score=0.7)

# Lenient pour actions moins critiques  
recaptcha_lenient = RecaptchaMiddleware(min_score=0.3)

# Ultra strict pour administration
recaptcha_admin = RecaptchaMiddleware(min_score=0.9)

# Contact/Newsletter
recaptcha_contact = RecaptchaMiddleware(min_score=0.4)

# ================================
# 🛠️ FONCTIONS HELPER
# ================================

def get_recaptcha_config() -> dict:
    """Retourne la configuration reCAPTCHA pour debug"""
    return {
        "site_key": RecaptchaConfig.SITE_KEY,
        "dev_mode": RecaptchaConfig.DEV_MODE,
        "min_score": RecaptchaConfig.MIN_SCORE,
        "skip_in_dev": RecaptchaConfig.SKIP_IN_DEV,
        "environment": settings.NODE_ENV
    }

async def test_recaptcha_connection() -> bool:
    """Teste la connexion à l'API Google reCAPTCHA"""
    try:
        test_token = "test-connection"
        result = await verify_recaptcha_token(test_token)
        return True
    except Exception as e:
        logger.error(f"Test de connexion reCAPTCHA échoué: {e}")
        return False