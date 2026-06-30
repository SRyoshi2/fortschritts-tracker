"""Pydantic-Schemas für Request/Response-Validierung."""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel
from models import GoalType


# ── Checklisten-Items ──────────────────────────────────────────────────────────

class ChecklistItemCreate(BaseModel):
    text: str
    order_index: int = 0


class ChecklistItemUpdate(BaseModel):
    text: Optional[str] = None
    completed: Optional[bool] = None
    order_index: Optional[int] = None


class ChecklistItemOut(BaseModel):
    id: int
    goal_id: int
    text: str
    completed: bool
    order_index: int

    model_config = {"from_attributes": True}


# ── Counter-Einträge ───────────────────────────────────────────────────────────

class CounterEntryCreate(BaseModel):
    entry_date: date
    note: Optional[str] = None


class CounterEntryOut(BaseModel):
    id: int
    goal_id: int
    entry_date: date
    note: Optional[str]

    model_config = {"from_attributes": True}


# ── Ziele ──────────────────────────────────────────────────────────────────────

class GoalCreate(BaseModel):
    title: str
    description: Optional[str] = None
    goal_type: GoalType
    start_date: date
    end_date: date
    target_count: Optional[int] = None
    reminder_days_before: int = 1
    # Checklisten-Items direkt beim Erstellen mitgeben
    checklist_items: list[ChecklistItemCreate] = []


class GoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    target_count: Optional[int] = None
    reminder_days_before: Optional[int] = None


class GoalOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    goal_type: GoalType
    start_date: date
    end_date: date
    target_count: Optional[int]
    reminder_days_before: int
    created_at: datetime
    checklist_items: list[ChecklistItemOut] = []
    counter_entries: list[CounterEntryOut] = []

    model_config = {"from_attributes": True}


# ── Fortschritts-Summary (berechnet) ──────────────────────────────────────────

class GoalProgress(BaseModel):
    goal_id: int
    goal_type: GoalType
    # Für Checkliste
    checklist_total: Optional[int] = None
    checklist_done: Optional[int] = None
    # Für Anzahl-Tracker
    counter_target: Optional[int] = None
    counter_current: Optional[int] = None
    # Allgemein
    percent: float
    days_remaining: int


# ── SMTP-Konfiguration ─────────────────────────────────────────────────────────

class SMTPConfigUpdate(BaseModel):
    host: Optional[str] = None
    port: int = 587
    username: Optional[str] = None
    password: Optional[str] = None
    sender_email: Optional[str] = None
    recipient_email: Optional[str] = None
    use_tls: bool = True
    enabled: bool = False


class SMTPConfigOut(BaseModel):
    host: Optional[str]
    port: int
    username: Optional[str]
    sender_email: Optional[str]
    recipient_email: Optional[str]
    use_tls: bool
    enabled: bool
    # Passwort wird nie zurückgegeben

    model_config = {"from_attributes": True}
