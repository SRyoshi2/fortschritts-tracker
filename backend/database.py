"""Datenbankverbindung und Session-Management mit SQLite."""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# SQLite-Datenbankdatei:
# - Docker: /data/tracker.db (per Volume gemountet)
# - Lokal (Entwicklung): ./tracker.db im backend-Verzeichnis
import os
_db_path = os.environ.get("DB_PATH", "./tracker.db")
DATABASE_URL = f"sqlite+aiosqlite:///{_db_path}"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    """Dependency für FastAPI-Routen – liefert eine Datenbank-Session."""
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    """Erstellt alle Tabellen beim Start der Anwendung."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
