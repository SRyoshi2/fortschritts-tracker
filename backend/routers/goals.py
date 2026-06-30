"""API-Endpunkte für Ziele (Goals)."""
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database import get_db
from models import Goal, ChecklistItem, CounterEntry, GoalType
from schemas import (
    GoalCreate, GoalUpdate, GoalOut,
    ChecklistItemCreate, ChecklistItemUpdate, ChecklistItemOut,
    CounterEntryCreate, CounterEntryOut,
    GoalProgress,
)

router = APIRouter(prefix="/api/goals", tags=["goals"])


# ── Hilfsfunktion: Fortschritt berechnen ──────────────────────────────────────

def calculate_progress(goal: Goal) -> GoalProgress:
    """Berechnet den Fortschritt eines Ziels."""
    today = date.today()
    days_remaining = max(0, (goal.end_date - today).days)

    if goal.goal_type == GoalType.CHECKLIST:
        total = len(goal.checklist_items)
        done = sum(1 for i in goal.checklist_items if i.completed)
        percent = (done / total * 100) if total > 0 else 0.0
        return GoalProgress(
            goal_id=goal.id,
            goal_type=goal.goal_type,
            checklist_total=total,
            checklist_done=done,
            percent=round(percent, 1),
            days_remaining=days_remaining,
        )
    else:
        current = len(goal.counter_entries)
        target = goal.target_count or 1
        percent = min(current / target * 100, 100.0)
        return GoalProgress(
            goal_id=goal.id,
            goal_type=goal.goal_type,
            counter_target=target,
            counter_current=current,
            percent=round(percent, 1),
            days_remaining=days_remaining,
        )


# ── Ziele CRUD ─────────────────────────────────────────────────────────────────

@router.get("/", response_model=list[GoalOut])
async def get_goals(db: AsyncSession = Depends(get_db)):
    """Alle Ziele abrufen."""
    result = await db.execute(
        select(Goal)
        .options(selectinload(Goal.checklist_items), selectinload(Goal.counter_entries))
        .order_by(Goal.created_at.desc())
    )
    return result.scalars().all()


@router.post("/", response_model=GoalOut, status_code=201)
async def create_goal(data: GoalCreate, db: AsyncSession = Depends(get_db)):
    """Neues Ziel erstellen."""
    if data.end_date < data.start_date:
        raise HTTPException(status_code=400, detail="Enddatum muss nach dem Startdatum liegen.")
    if data.goal_type == GoalType.COUNTER and not data.target_count:
        raise HTTPException(status_code=400, detail="Anzahl-Tracker benötigt einen Zielwert.")

    goal = Goal(
        title=data.title,
        description=data.description,
        goal_type=data.goal_type,
        start_date=data.start_date,
        end_date=data.end_date,
        target_count=data.target_count,
        reminder_days_before=data.reminder_days_before,
    )
    db.add(goal)
    await db.flush()  # ID generieren

    # Checklisten-Items direkt anlegen
    for idx, item in enumerate(data.checklist_items):
        db.add(ChecklistItem(
            goal_id=goal.id,
            text=item.text,
            order_index=item.order_index if item.order_index else idx,
        ))

    await db.commit()
    await db.refresh(goal)

    # Beziehungen nachladen
    result = await db.execute(
        select(Goal)
        .options(selectinload(Goal.checklist_items), selectinload(Goal.counter_entries))
        .where(Goal.id == goal.id)
    )
    return result.scalar_one()


@router.get("/{goal_id}", response_model=GoalOut)
async def get_goal(goal_id: int, db: AsyncSession = Depends(get_db)):
    """Ein einzelnes Ziel abrufen."""
    result = await db.execute(
        select(Goal)
        .options(selectinload(Goal.checklist_items), selectinload(Goal.counter_entries))
        .where(Goal.id == goal_id)
    )
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Ziel nicht gefunden.")
    return goal


@router.patch("/{goal_id}", response_model=GoalOut)
async def update_goal(goal_id: int, data: GoalUpdate, db: AsyncSession = Depends(get_db)):
    """Ziel-Metadaten aktualisieren."""
    result = await db.execute(
        select(Goal)
        .options(selectinload(Goal.checklist_items), selectinload(Goal.counter_entries))
        .where(Goal.id == goal_id)
    )
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Ziel nicht gefunden.")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(goal, field, value)

    await db.commit()
    await db.refresh(goal)
    return goal


@router.delete("/{goal_id}", status_code=204)
async def delete_goal(goal_id: int, db: AsyncSession = Depends(get_db)):
    """Ziel löschen."""
    result = await db.execute(select(Goal).where(Goal.id == goal_id))
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Ziel nicht gefunden.")
    await db.delete(goal)
    await db.commit()


@router.get("/{goal_id}/progress", response_model=GoalProgress)
async def get_goal_progress(goal_id: int, db: AsyncSession = Depends(get_db)):
    """Fortschritt eines Ziels berechnen."""
    result = await db.execute(
        select(Goal)
        .options(selectinload(Goal.checklist_items), selectinload(Goal.counter_entries))
        .where(Goal.id == goal_id)
    )
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Ziel nicht gefunden.")
    return calculate_progress(goal)


# ── Checklisten-Items ──────────────────────────────────────────────────────────

@router.patch("/{goal_id}/items/{item_id}", response_model=ChecklistItemOut)
async def update_checklist_item(
    goal_id: int, item_id: int, data: ChecklistItemUpdate, db: AsyncSession = Depends(get_db)
):
    """Checklisten-Item aktualisieren (z.B. abhaken)."""
    result = await db.execute(
        select(ChecklistItem).where(ChecklistItem.id == item_id, ChecklistItem.goal_id == goal_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Item nicht gefunden.")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)
    return item


@router.post("/{goal_id}/items", response_model=ChecklistItemOut, status_code=201)
async def add_checklist_item(
    goal_id: int, data: ChecklistItemCreate, db: AsyncSession = Depends(get_db)
):
    """Neues Item zur Checkliste hinzufügen."""
    result = await db.execute(select(Goal).where(Goal.id == goal_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Ziel nicht gefunden.")

    item = ChecklistItem(goal_id=goal_id, text=data.text, order_index=data.order_index)
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.delete("/{goal_id}/items/{item_id}", status_code=204)
async def delete_checklist_item(goal_id: int, item_id: int, db: AsyncSession = Depends(get_db)):
    """Checklisten-Item löschen."""
    result = await db.execute(
        select(ChecklistItem).where(ChecklistItem.id == item_id, ChecklistItem.goal_id == goal_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Item nicht gefunden.")
    await db.delete(item)
    await db.commit()


# ── Counter-Einträge ───────────────────────────────────────────────────────────

@router.post("/{goal_id}/entries", response_model=CounterEntryOut, status_code=201)
async def add_counter_entry(
    goal_id: int, data: CounterEntryCreate, db: AsyncSession = Depends(get_db)
):
    """Tagesziel erreicht – Eintrag hinzufügen."""
    result = await db.execute(select(Goal).where(Goal.id == goal_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Ziel nicht gefunden.")

    # Doppelten Eintrag am selben Tag verhindern
    existing = await db.execute(
        select(CounterEntry).where(
            CounterEntry.goal_id == goal_id,
            CounterEntry.entry_date == data.entry_date,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Für dieses Datum existiert bereits ein Eintrag.")

    entry = CounterEntry(goal_id=goal_id, entry_date=data.entry_date, note=data.note)
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


@router.delete("/{goal_id}/entries/{entry_id}", status_code=204)
async def delete_counter_entry(goal_id: int, entry_id: int, db: AsyncSession = Depends(get_db)):
    """Counter-Eintrag löschen."""
    result = await db.execute(
        select(CounterEntry).where(CounterEntry.id == entry_id, CounterEntry.goal_id == goal_id)
    )
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Eintrag nicht gefunden.")
    await db.delete(entry)
    await db.commit()
