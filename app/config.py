import os

# База данных
DATABASE_URL = (
    f"postgresql+asyncpg://"
    f"{os.getenv('POSTGRES_USER')}:"
    f"{os.getenv('POSTGRES_PASSWORD')}@"
    f"{os.getenv('POSTGRES_HOST')}:"
    f"{os.getenv('POSTGRES_PORT')}/"
    f"{os.getenv('POSTGRES_DB')}"
)

# Redis
REDIS_URL = (
    f"redis://{os.getenv('REDIS_HOST')}:"
    f"{os.getenv('REDIS_PORT')}"
)