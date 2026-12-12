#!/usr/bin/env python3
"""
Follow-up Reminder Automation for TrustGuard AI Fundraising
============================================================

This script reads the Outreachr vault database and generates follow-up reminders
based on the outreach cadence defined in FUNDRAISING_STRATEGY.md:

Default cadence:
- Day 0: Initial outbound
- Day 4-5: Short follow-up with one new data point
- Day 10-12: Final follow-up with clean close

Usage:
    python followup_reminders.py --vault ~/.local/share/outreachr/outreachr.sqlite
    python followup_reminders.py --vault ~/outreachr.sqlite --dry-run
"""

import argparse
import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum

class PipelineStage(Enum):
    RESEARCHING = "researching"
    READY = "ready"
    INTRO_REQUESTED = "intro_requested"
    CONTACTED = "contacted"
    MEETING = "meeting"
    DILIGENCE = "diligence"
    PARTNER_MEETING = "partner_meeting"
    SOFT_CIRCLE = "soft_circle"
    COMMITTED = "committed"
    PASSED = "passed"
    NOT_NOW = "not_now"

@dataclass
class Investor:
    id: str
    name: str
    kind: str
    pipeline_stage: Optional[str]
    last_message_at: Optional[str]
    next_action_at: Optional[str]
    next_action: Optional[str]
    fit_score: Optional[int]
    website: Optional[str]
    description: Optional[str]

@dataclass
class Person:
    id: str
    firm_id: str
    full_name: str
    title: Optional[str]
    email: Optional[str]
    work_email: Optional[str]
    personal_email: Optional[str]
    linkedin_url: Optional[str]
    x_url: Optional[str]
    contacted: bool
    replied: bool
    last_interaction_at: Optional[str]

@dataclass
class FollowUpAction:
    investor_id: str
    investor_name: str
    person_id: Optional[str]
    person_name: Optional[str]
    stage: str
    days_since_contact: int
    action_type: str  # "followup_1", "followup_2", "meeting_prep", "diligence_check"
    suggested_date: str
    notes: str

def connect_vault(vault_path: str) -> sqlite3.Connection:
    """Connect to the Outreachr SQLite vault."""
    conn = sqlite3.connect(vault_path)
    conn.row_factory = sqlite3.Row
    return conn

def load_investors(conn: sqlite3.Connection) -> List[Investor]:
    """Load investors with their pipeline status and last contact info."""
    cursor = conn.cursor()

    # Get firms with target info
    query = """
    SELECT
        f.id, f.name, f.investor_type as kind, f.website, f.description,
        t.stage, t.disposition, t.next_action_at, t.owner_note as next_action,
        t.fit_score,
        (
            SELECT MAX(occurred_at) FROM (
                SELECT COALESCE(s.completed_at, s.reserved_at) as occurred_at
                FROM send_ledger s JOIN people p ON p.id = s.recipient_person_id
                WHERE p.firm_id = f.id
                UNION ALL
                SELECT e.occurred_at
                FROM mail_events e JOIN people p ON p.id = e.person_id
                WHERE p.firm_id = f.id
            )
        ) as last_message_at
    FROM firms f
    LEFT JOIN targets t ON t.firm_id = f.id AND t.person_id IS NULL
    WHERE t.id IS NOT NULL
    ORDER BY f.name
    """

    investors = []
    for row in cursor.execute(query):
        # Map DB stage to UI stage
        db_to_ui = {
            'research': 'researching',
            'qualified': 'ready',
            'ready_to_contact': 'ready',
            'intro_requested': 'intro_requested',
            'contacted': 'contacted',
            'meeting': 'meeting',
            'diligence': 'diligence',
            'partner_meeting': 'partner_meeting',
            'term_sheet': 'soft_circle',
            'committed': 'committed',
            'passed': 'passed',
        }
        stage = db_to_ui.get(row['stage'], row['stage']) if row['stage'] else None
        if row['disposition'] == 'not_now':
            stage = 'not_now'

        investors.append(Investor(
            id=row['id'],
            name=row['name'],
            kind=row['kind'],
            pipeline_stage=stage,
            last_message_at=row['last_message_at'],
            next_action_at=row['next_action_at'],
            next_action=row['next_action'],
            fit_score=row['fit_score'],
            website=row['website'],
            description=row['description'],
        ))
    return investors

def load_people(conn: sqlite3.Connection) -> List[Person]:
    """Load people (contacts) with their communication status."""
    cursor = conn.cursor()

    query = """
    SELECT
        p.id, p.firm_id, p.full_name, p.title, p.city,
        (
            SELECT c.value FROM contact_methods c
            WHERE c.person_id = p.id AND c.kind = 'work_email' AND c.is_primary = 1
            ORDER BY c.updated_at DESC LIMIT 1
        ) as work_email,
        (
            SELECT c.value FROM contact_methods c
            WHERE c.person_id = p.id AND c.kind = 'personal_email' AND c.is_primary = 1
            ORDER BY c.updated_at DESC LIMIT 1
        ) as personal_email,
        (
            SELECT c.value FROM contact_methods c
            WHERE c.person_id = p.id AND c.kind = 'linkedin' AND c.is_primary = 1
            ORDER BY c.updated_at DESC LIMIT 1
        ) as linkedin_url,
        (
            SELECT c.value FROM contact_methods c
            WHERE c.person_id = p.id AND c.kind = 'x' AND c.is_primary = 1
            ORDER BY c.updated_at DESC LIMIT 1
        ) as x_url,
        (
            SELECT MAX(occurred_at) FROM (
                SELECT COALESCE(s.completed_at, s.reserved_at) as occurred_at
                FROM send_ledger s WHERE s.recipient_person_id = p.id
                UNION ALL
                SELECT e.occurred_at FROM mail_events e WHERE e.person_id = p.id
            )
        ) as last_interaction_at,
        EXISTS(SELECT 1 FROM send_ledger WHERE recipient_person_id = p.id) as contacted,
        EXISTS(SELECT 1 FROM mail_events WHERE person_id = p.id AND direction = 'inbound' AND kind = 'reply') as replied
    FROM people p
    WHERE p.firm_id IS NOT NULL
    ORDER BY p.full_name
    """

    people = []
    for row in cursor.execute(query):
        email = row['work_email'] or row['personal_email']
        people.append(Person(
            id=row['id'],
            firm_id=row['firm_id'],
            full_name=row['full_name'],
            title=row['title'],
            email=email,
            work_email=row['work_email'],
            personal_email=row['personal_email'],
            linkedin_url=row['linkedin_url'],
            x_url=row['x_url'],
            contacted=bool(row['contacted']),
            replied=bool(row['replied']),
            last_interaction_at=row['last_interaction_at'],
        ))
    return people

def calculate_days_since(date_str: Optional[str]) -> Optional[int]:
    """Calculate days since a given ISO date string."""
    if not date_str:
        return None
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return (datetime.now(dt.tzinfo) - dt).days
    except Exception:
        return None

def generate_followups(investors: List[Investor], people: List[Person]) -> List[FollowUpAction]:
    """Generate follow-up actions based on cadence rules."""
    actions = []
    now = datetime.now()

    # Build person lookup by firm
    people_by_firm = {}
    for person in people:
        if person.firm_id not in people_by_firm:
            people_by_firm[person.firm_id] = []
        people_by_firm[person.firm_id].append(person)

    for investor in investors:
        # Skip committed/passed/not_now
        if investor.pipeline_stage in ['committed', 'passed', 'not_now']:
            continue

        firm_people = people_by_firm.get(investor.id, [])
        primary_person = firm_people[0] if firm_people else None

        days_since_last = calculate_days_since(investor.last_message_at)

        # Stage-specific follow-up logic
        if investor.pipeline_stage == 'contacted':
            # Day 4-5: First follow-up
            if days_since_last is not None and 3 <= days_since_last <= 6:
                actions.append(FollowUpAction(
                    investor_id=investor.id,
                    investor_name=investor.name,
                    person_id=primary_person.id if primary_person else None,
                    person_name=primary_person.full_name if primary_person else None,
                    stage=investor.pipeline_stage,
                    days_since_contact=days_since_last,
                    action_type="followup_1",
                    suggested_date=(now + timedelta(days=1)).strftime('%Y-%m-%d'),
                    notes=f"First follow-up (Day {days_since_last}). Add one new data point: product update, metric, or relevant news."
                ))
            # Day 10-12: Final follow-up
            elif days_since_last is not None and 9 <= days_since_last <= 14:
                actions.append(FollowUpAction(
                    investor_id=investor.id,
                    investor_name=investor.name,
                    person_id=primary_person.id if primary_person else None,
                    person_name=primary_person.full_name if primary_person else None,
                    stage=investor.pipeline_stage,
                    days_since_contact=days_since_last,
                    action_type="followup_2",
                    suggested_date=(now + timedelta(days=1)).strftime('%Y-%m-%d'),
                    notes=f"Final follow-up (Day {days_since_last}). Clean close: 'If not a fit now, happy to reconnect in 6 months.'"
                ))
            # Overdue: No response after 14+ days
            elif days_since_last is not None and days_since_last > 14:
                actions.append(FollowUpAction(
                    investor_id=investor.id,
                    investor_name=investor.name,
                    person_id=primary_person.id if primary_person else None,
                    person_name=primary_person.full_name if primary_person else None,
                    stage=investor.pipeline_stage,
                    days_since_contact=days_since_last,
                    action_type="followup_overdue",
                    suggested_date=(now + timedelta(days=1)).strftime('%Y-%m-%d'),
                    notes=f"No response after {days_since_last} days. Consider moving to 'not_now' or trying different contact/channel."
                ))

        elif investor.pipeline_stage == 'meeting':
            # Meeting prep reminder (day before)
            if investor.next_action_at:
                try:
                    meeting_dt = datetime.fromisoformat(investor.next_action_at.replace('Z', '+00:00'))
                    days_until = (meeting_dt - now).days
                    if days_until == 1:
                        actions.append(FollowUpAction(
                            investor_id=investor.id,
                            investor_name=investor.name,
                            person_id=primary_person.id if primary_person else None,
                            person_name=primary_person.full_name if primary_person else None,
                            stage=investor.pipeline_stage,
                            days_since_contact=days_since_last or 0,
                            action_type="meeting_prep",
                            suggested_date=now.strftime('%Y-%m-%d'),
                            notes=f"Meeting tomorrow with {primary_person.full_name if primary_person else 'investor'}. Prep: deck, metrics, questions."
                        ))
                except Exception:
                    pass

        elif investor.pipeline_stage == 'diligence':
            # Weekly diligence check
            if days_since_last is not None and days_since_last >= 7:
                actions.append(FollowUpAction(
                    investor_id=investor.id,
                    investor_name=investor.name,
                    person_id=primary_person.id if primary_person else None,
                    person_name=primary_person.full_name if primary_person else None,
                    stage=investor.pipeline_stage,
                    days_since_contact=days_since_last,
                    action_type="diligence_check",
                    suggested_date=now.strftime('%Y-%m-%d'),
                    notes=f"Diligence in progress, {days_since_last} days since last touch. Send update: new data, customer LOI, or technical milestone."
                ))

        elif investor.pipeline_stage in ['ready', 'intro_requested']:
            # Ready to contact but not yet contacted
            if investor.next_action_at:
                try:
                    action_dt = datetime.fromisoformat(investor.next_action_at.replace('Z', '+00:00'))
                    if action_dt <= now:
                        actions.append(FollowUpAction(
                            investor_id=investor.id,
                            investor_name=investor.name,
                            person_id=primary_person.id if primary_person else None,
                            person_name=primary_person.full_name if primary_person else None,
                            stage=investor.pipeline_stage,
                            days_since_contact=0,
                            action_type="initial_outreach",
                            suggested_date=now.strftime('%Y-%m-%d'),
                            notes=f"Ready to contact. Next action: {investor.next_action or 'Send initial outreach'}. Use appropriate template (A=angel, B=VC, C=accelerator)."
                        ))
                except Exception:
                    pass

    return actions

def format_output(actions: List[FollowUpAction], format_type: str = 'table') -> str:
    """Format follow-up actions for display."""
    if not actions:
        return "✅ No follow-up actions needed at this time."

    if format_type == 'json':
        return json.dumps([{
            'investor_id': a.investor_id,
            'investor_name': a.investor_name,
            'person_id': a.person_id,
            'person_name': a.person_name,
            'stage': a.stage,
            'days_since_contact': a.days_since_contact,
            'action_type': a.action_type,
            'suggested_date': a.suggested_date,
            'notes': a.notes,
        } for a in actions], indent=2)

    # Table format
    lines = []
    lines.append(f"📋 Follow-Up Reminders ({len(actions)} actions)")
    lines.append("=" * 80)

    # Group by action type
    by_type = {}
    for a in actions:
        if a.action_type not in by_type:
            by_type[a.action_type] = []
        by_type[a.action_type].append(a)

    type_labels = {
        'initial_outreach': '🎯 Initial Outreach',
        'followup_1': '📬 Follow-up #1 (Day 4-5)',
        'followup_2': '📬 Follow-up #2 (Day 10-12)',
        'followup_overdue': '⚠️  Overdue / No Response',
        'meeting_prep': '🤝 Meeting Preparation',
        'diligence_check': '🔍 Diligence Check-in',
    }

    for action_type, type_actions in by_type.items():
        label = type_labels.get(action_type, action_type)
        lines.append(f"\n{label} ({len(type_actions)}):")
        lines.append("-" * 40)
        for a in type_actions:
            person_info = f" → {a.person_name}" if a.person_name else ""
            lines.append(f"  • {a.investor_name}{person_info}")
            lines.append(f"    Stage: {a.stage} | Days since contact: {a.days_since_contact}")
            lines.append(f"    Action: {a.notes}")
            lines.append(f"    Suggested: {a.suggested_date}")
            lines.append("")

    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description='Generate follow-up reminders from Outreachr vault')
    parser.add_argument('--vault', required=True, help='Path to Outreachr SQLite vault')
    parser.add_argument('--format', choices=['table', 'json'], default='table', help='Output format')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be done without writing')
    parser.add_argument('--output', help='Write output to file instead of stdout')

    args = parser.parse_args()

    vault_path = Path(args.vault).expanduser()
    if not vault_path.exists():
        print(f"❌ Vault not found: {vault_path}")
        print("   Run Outreachr desktop app first to create the vault, or check the path.")
        print("   Typical locations:")
        print("     - ~/.local/share/outreachr/outreachr.sqlite (Linux)")
        print("     - ~/Library/Application Support/outreachr/outreachr.sqlite (macOS)")
        print("     - %APPDATA%/outreachr/outreachr.sqlite (Windows)")
        return 1

    print(f"📂 Reading vault: {vault_path}")
    conn = connect_vault(str(vault_path))

    try:
        investors = load_investors(conn)
        people = load_people(conn)
        print(f"   Loaded {len(investors)} targeted investors, {len(people)} contacts")

        actions = generate_followups(investors, people)
        output = format_output(actions, args.format)

        if args.output:
            Path(args.output).write_text(output)
            print(f"✅ Written to {args.output}")
        else:
            print(output)

    finally:
        conn.close()

    return 0

if __name__ == '__main__':
    exit(main())