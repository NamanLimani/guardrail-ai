import os
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker

# 1. Grab the URL from the environment
database_url = os.getenv("DATABASE_URL", "")

# 2. THE BULLETPROOF FIX: Forcefully correct the asyncpg driver string
if "sslmode=" in database_url:
    database_url = database_url.replace("sslmode=", "ssl=")

# 3. Create the Engine
engine = create_async_engine(database_url, echo=False, pool_pre_ping=True, pool_recycle=300)

async def init_db():
    # Import here to avoid circular imports
    from app.models import SQLModel
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

async def get_session() -> AsyncSession:
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session

# Exposed for background tasks (like our document processor)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
