"""E-Mail-Erinnerungsservice für ablaufende Ziele."""
import smtplib
import ssl
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database import AsyncSessionLocal
from models import Goal, GoalType, SMTPConfig


def build_email_html(goal: Goal, days_remaining: int) -> str:
    """Erstellt den HTML-Inhalt der Erinnerungsmail."""
    if goal.goal_type == GoalType.CHECKLIST:
        total = len(goal.checklist_items)
        done = sum(1 for i in goal.checklist_items if i.completed)
        percent = round(done / total * 100, 1) if total > 0 else 0
        fortschritt = f"{done}/{total} Aufgaben erledigt ({percent}%)"
    else:
        current = len(goal.counter_entries)
        target = goal.target_count or 1
        percent = round(min(current / target * 100, 100), 1)
        fortschritt = f"{current}/{target} Tage erreicht ({percent}%)"

    tage_text = "morgen" if days_remaining == 1 else f"in {days_remaining} Tagen"

    return f"""
    <html><body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #6366f1;">⏰ Erinnerung: Dein Ziel läuft {tage_text} ab</h2>
        <div style="background: #f1f5f9; border-radius: 12px; padding: 20px; margin: 20px 0;">
            <h3 style="margin: 0 0 8px 0; color: #1e293b;">{goal.title}</h3>
            {"<p style='color: #64748b; margin: 0 0 16px 0;'>" + goal.description + "</p>" if goal.description else ""}
            <div style="background: #e2e8f0; border-radius: 8px; height: 12px; margin: 12px 0;">
                <div style="background: #6366f1; border-radius: 8px; height: 12px; width: {percent}%;"></div>
            </div>
            <p style="color: #475569; margin: 8px 0 0 0;"><strong>Fortschritt:</strong> {fortschritt}</p>
            <p style="color: #475569; margin: 4px 0 0 0;"><strong>Enddatum:</strong> {goal.end_date.strftime('%d.%m.%Y')}</p>
        </div>
        <p style="color: #94a3b8; font-size: 12px;">Diese Mail wurde vom Fortschritts-Tracker gesendet.</p>
    </body></html>
    """


async def send_reminder_emails():
    """
    Wird täglich vom Scheduler aufgerufen.
    Prüft alle Ziele und sendet Erinnerungen wenn nötig.
    """
    async with AsyncSessionLocal() as db:
        # SMTP-Konfiguration laden
        result = await db.execute(select(SMTPConfig).where(SMTPConfig.id == 1))
        config = result.scalar_one_or_none()

        if not config or not config.enabled or not config.host:
            return  # SMTP nicht konfiguriert oder deaktiviert

        # Alle aktiven Ziele laden
        today = date.today()
        result = await db.execute(
            select(Goal)
            .options(selectinload(Goal.checklist_items), selectinload(Goal.counter_entries))
        )
        goals = result.scalars().all()

        for goal in goals:
            days_remaining = (goal.end_date - today).days

            # Erinnerung nur wenn Ablauf genau in reminder_days_before Tagen
            if days_remaining != goal.reminder_days_before:
                continue

            # Bereits 100% erreicht? Keine Erinnerung nötig.
            if goal.goal_type == GoalType.CHECKLIST:
                total = len(goal.checklist_items)
                done = sum(1 for i in goal.checklist_items if i.completed)
                if total > 0 and done == total:
                    continue
            else:
                if len(goal.counter_entries) >= (goal.target_count or 1):
                    continue

            # Mail versenden
            try:
                await _send_mail(config, goal, days_remaining)
            except Exception as e:
                print(f"[E-Mail] Fehler beim Senden für Ziel '{goal.title}': {e}")


async def _send_mail(config: SMTPConfig, goal: Goal, days_remaining: int):
    """Versendet eine einzelne Erinnerungsmail."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"⏰ Erinnerung: '{goal.title}' läuft {'morgen' if days_remaining == 1 else f'in {days_remaining} Tagen'} ab"
    msg["From"] = config.sender_email
    msg["To"] = config.recipient_email

    html_content = build_email_html(goal, days_remaining)
    msg.attach(MIMEText(html_content, "html"))

    context = ssl.create_default_context()

    if config.use_tls:
        with smtplib.SMTP(config.host, config.port) as server:
            server.starttls(context=context)
            if config.username and config.password:
                server.login(config.username, config.password)
            server.sendmail(config.sender_email, config.recipient_email, msg.as_string())
    else:
        with smtplib.SMTP_SSL(config.host, config.port, context=context) as server:
            if config.username and config.password:
                server.login(config.username, config.password)
            server.sendmail(config.sender_email, config.recipient_email, msg.as_string())
