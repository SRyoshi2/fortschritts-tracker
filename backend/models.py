"""Datenbankmodelle für den Fortschritts-Tracker."""
from datetime import date, datetime
from enum import Enum as PyEnum
from sqlalchemy import String, Text, Integer, Boolean, Date, DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class GoalType(str, PyEnum):
    """Zieltyp: Checkliste oder Anzahl-Tracker."""
    CHECKLIST = "checklist"
    COUNTER = "counter"


class Goal(Base):
    """Ein Ziel mit Zeitraum, Typ und optionaler Beschreibung."""
    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    goal_type: Mapped[GoalType] = mapped_column(Enum(GoalType), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    # Nur für Anzahl-Tracker: Zielwert (z.B. 7 Tage)
    target_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Erinnerungseinstellungen pro Ziel
    reminder_days_before: Mapped[int] = mapped_column(Integer, default=1)

    # Beziehungen
    checklist_items: Mapped[list["ChecklistItem"]] = relationship(
        "ChecklistItem", back_populates="goal", cascade="all, delete-orphan"
    )
    counter_entries: Mapped[list["CounterEntry"]] = relationship(
        "CounterEntry", back_populates="goal", cascade="all, delete-orphan"
    )


class ChecklistItem(Base):
    """Eine einzelne Aufgabe innerhalb einer Checkliste."""
    __tablename__ = "checklist_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    goal_id: Mapped[int] = mapped_column(Integer, ForeignKey("goals.id"), nullable=False)
    text: Mapped[str] = mapped_column(String(500), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    goal: Mapped["Goal"] = relationship("Goal", back_populates="checklist_items")


class CounterEntry(Base):
    """Ein Eintrag für einen Anzahl-Tracker (ein Eintrag = Tagesziel erreicht)."""
    __tablename__ = "counter_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    goal_id: Mapped[int] = mapped_column(Integer, ForeignKey("goals.id"), nullable=False)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    note: Mapped[str | None] = mapped_column(String(300), nullable=True)

    goal: Mapped["Goal"] = relationship("Goal", back_populates="counter_entries")


class SMTPConfig(Base):
    """SMTP-Konfiguration für E-Mail-Erinnerungen (nur ein Eintrag)."""
    __tablename__ = "smtp_config"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    host: Mapped[str | None] = mapped_column(String(200), nullable=True)
    port: Mapped[int] = mapped_column(Integer, default=587)
    username: Mapped[str | None] = mapped_column(String(200), nullable=True)
    password: Mapped[str | None] = mapped_column(String(200), nullable=True)
    sender_email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    recipient_email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    use_tls: Mapped[bool] = mapped_column(Boolean, default=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
