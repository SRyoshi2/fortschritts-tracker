"""API-Endpunkte für SMTP-Einstellungen."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models import SMTPConfig
from schemas import SMTPConfigUpdate, SMTPConfigOut

router = APIRouter(prefix="/api/settings", tags=["settings"])


async def get_or_create_config(db: AsyncSession) -> SMTPConfig:
    """SMTP-Konfiguration laden oder neu anlegen."""
    result = await db.execute(select(SMTPConfig).where(SMTPConfig.id == 1))
    config = result.scalar_one_or_none()
    if not config:
        config = SMTPConfig(id=1)
        db.add(config)
        await db.commit()
        await db.refresh(config)
    return config


@router.get("/smtp", response_model=SMTPConfigOut)
async def get_smtp_config(db: AsyncSession = Depends(get_db)):
    """Aktuelle SMTP-Konfiguration abrufen (Passwort wird nicht zurückgegeben)."""
    return await get_or_create_config(db)


@router.put("/smtp", response_model=SMTPConfigOut)
async def update_smtp_config(data: SMTPConfigUpdate, db: AsyncSession = Depends(get_db)):
    """SMTP-Konfiguration speichern."""
    config = await get_or_create_config(db)

    for field, value in data.model_dump().items():
        setattr(config, field, value)

    await db.commit()
    await db.refresh(config)
    return config
