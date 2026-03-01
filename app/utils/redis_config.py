import redis
from fastapi import FastAPI
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from app.utils.config import settings

# 1) Client Redis global (redis-py)
redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD or None,
    decode_responses=True  # Retourne des str, pas des bytes
)

def configure_redis(app: FastAPI) -> None:
    """
    Initialise Redis et configure FastAPICache avec un backend Redis.

    À appeler dans main.py → configure_redis(app)
    """

    @app.on_event("startup")
    async def startup_redis():
        FastAPICache.init(
            backend=RedisBackend(redis_client),
            prefix=settings.CACHE_PREFIX,
            expire=settings.REDIS_TTL,
            enable=True
        )

    @app.on_event("shutdown")
    async def shutdown_redis():
        try:
            # redis-py ≥5 ne supporte pas `await redis_client.close()`
            redis_client.close()
        except Exception as e:
            print("⚠️ Erreur fermeture Redis :", e)

def get_redis_client() -> redis.Redis:
    """
    Retourne le client Redis global (pour accès direct)
    """
    return redis_client
