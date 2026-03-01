# app/utils/config.py

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Base de données
    DB_HOST: str
    DB_PORT: int = 5432
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    # Tokens
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_DAYS: int
    ALGORITHM: str
    PRIVATE_KEY_PATH: str
    PUBLIC_KEY_PATH: str

    # Environnement
    ENVIRONMENT: str = "development"

    # Mail
    MAIL_HOST: str
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_PORT: int 

    # Autres paramètres
    MITTO_API_KEY: str
    APP_URL: str
    UPLOAD_DIRECTORY: str
    FRONTEnd_URL: str
    
    CORS_ORIGINS: str

    # Ajout des variables non définies pour éviter "extra inputs are not permitted"
    APP_NAME: str = "Campus Afrique"
    SECRET_KEY: str
    STRIPE_SECRET_KEY: str
    DEBUG: bool = False  
    ALLOWED_HOSTS: str = "*"

    # Paramètres de capture d'IP
    CAPTURE_REQUEST_IP: bool
    
    # Configuration pour RabbitMQ (broker Celery)
    RABBITMQ_USER: str = "admin"
    RABBITMQ_PASSWORD: str = "fYmqFQ9QpNKp4qyw"
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_VHOST: str = "/"
    
    # Configuration Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = "fYmqFQ9QpNKp4qyw"
    REDIS_TTL: int = 1800
    CACHE_PREFIX: str = "campus_afrique_cache"
    
    # ================================
    # 🔐 GOOGLE reCAPTCHA CONFIGURATION
    # ================================
    RECAPTCHA_SITE_KEY: str = "6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI"
    RECAPTCHA_SECRET_KEY: str = "6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe"
    NODE_ENV: str = "development"
    RECAPTCHA_MIN_SCORE: float = 0.5
    RECAPTCHA_TIMEOUT: int = 5
    RECAPTCHA_SKIP_IN_DEV: bool = True
    CONTACT_RECEPTION_EMAIL: str = "contact@campus-afrique.com"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"

    @property
    def DATABASE_URI(self) -> str:
        """Génère dynamiquement la chaîne de connexion PostgreSQL"""
        return f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def IS_DEVELOPMENT(self) -> bool:
        """Vérifie si on est en mode développement"""
        return self.NODE_ENV.lower() in ["development", "dev"]
    
    @property
    def IS_PRODUCTION(self) -> bool:
        """Vérifie si on est en mode production"""
        return self.NODE_ENV.lower() in ["production", "prod"]

# Instanciation des settings
settings = Settings()
