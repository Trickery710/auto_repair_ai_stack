import os

def env(key: str, default: str | None = None) -> str:
    v = os.getenv(key, default)
    if v is None:
        raise RuntimeError(f"Missing required env var: {key}")
    return v

POSTGRES_HOST = env("POSTGRES_HOST", "postgres")
POSTGRES_PORT = int(env("POSTGRES_PORT", "5432"))
POSTGRES_DB = env("POSTGRES_DB", "autorepair")
POSTGRES_USER = env("POSTGRES_USER", "autorepair")
POSTGRES_PASSWORD = env("POSTGRES_PASSWORD", "autorepair")

REDIS_URL = env("REDIS_URL", "redis://redis:6379/0")

NEO4J_URI = env("NEO4J_URI", "bolt://neo4j:7687")
NEO4J_USER = env("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = env("NEO4J_PASSWORD", "neo4jpassword")

NHTSA_VPIC_BASE = env("NHTSA_VPIC_BASE", "https://vpic.nhtsa.dot.gov/api/vehicles")
