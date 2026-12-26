import os

SECRET_KEY = os.environ.get("SUPERSET_SECRET_KEY", "change-me")

SQLALCHEMY_DATABASE_URI = "postgresql://superset:superset@superset-db:5432/superset"

CACHE_CONFIG = {
    "CACHE_TYPE": "RedisCache",
    "CACHE_DEFAULT_TIMEOUT": 300,
    "CACHE_KEY_PREFIX": "superset_",
    "CACHE_REDIS_URL": "redis://superset-redis:6379/0",
}
