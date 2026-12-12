#!/usr/bin/env python3
"""
Weekly Fundraising Review — TrustGuard AI
==========================================

Generates a weekly fundraising pipeline review report from Outreachr vault.
Run every Monday to track progress and adjust strategy.

Usage:
    python weekly_review.py --vault ~/.local/share/outreachr/outreachr.sqlite --output ~/fundraising_review_$(date +%Y-%m-%d).md
"""

import argparse
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from collections import Counter

@dataclass
class PipelineMetrics:
    total_targeted: int
    by_stage: Dict[str, int]
    contacted_count: int
    replied_count: int
    meetings_count: int
    committed_amount: int
    soft_circle_amount: int
    avg_fit_score: float
    new_this_week: int
    moved_forward: int
    stalled: int

def connect_vault(vault_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(vault_path)
    conn.row_factory = sqlite3.Row
    return conn

def get_pipeline_metrics(conn: sqlite3.Connection, weeks_back: int = 1) -> PipelineMetrics:
    """Calculate pipeline metrics for the last N weeks."""
    cursor = conn.cursor()
    since_date = (datetime.now() - timedelta(weeks=weeks_back)).isoformat()

    # Total targeted
    total_targeted = cursor.execute("SELECT COUNT(*) FROM targets WHERE person_id IS NULL").fetchone()[0]

    # By stage
    stage_rows = cursor.execute("""
        SELECT
            CASE
                WHEN stage = 'research' THEN 'researching'
                WHEN stage = 'qualified' THEN 'ready'
                WHEN stage = 'ready_to_contact' THEN 'ready'
                ELSE stage
            END as ui_stage,
            COUNT(*) as count
        FROM targets
        WHERE person_id IS NULL
        GROUP BY stage
    """).fetchall()

    by_stage = {row['ui_stage']: row['count'] for row in stage_rows}

    # Contacted & replied
    contacted = cursor.execute("""
        SELECT COUNT(DISTINCT p.id) FROM people p
        JOIN targets t ON t.firm_id = p.firm_id AND t.person_id IS NULL
        WHERE EXISTS(SELECT 1 FROM send_ledger WHERE recipient_person_id = p.id)
    """).fetchone()[0]

    replied = cursor.execute("""
        SELECT COUNT(DISTINCT p.id) FROM people p
        JOIN targets t ON t.firm_id = p.firm_id AND t.person_id IS NULL
        WHERE EXISTS(SELECT 1 FROM mail_events WHERE person_id = p.id AND direction = 'inbound' AND kind = 'reply')
    """).fetchone()[0]

    # Meetings (last N weeks)
    meetings = cursor.execute("""
        SELECT COUNT(*) FROM meetings m
        JOIN targets t ON t.id = m.target_id
        WHERE m.starts_at >= ? AND m.status != 'cancelled'
    """, [since_date]).fetchone()[0]

    # Committed & soft circle amounts
    committed = cursor.execute("""
        SELECT COALESCE(SUM(expected_check_usd), 0) FROM targets
        WHERE stage = 'committed' AND person_id IS NULL
    """).fetchone()[0]

    soft_circle = cursor.execute("""
        SELECT COALESCE(SUM(expected_check_usd), 0) FROM targets
        WHERE stage = 'term_sheet' AND person_id IS NULL
    """).fetchone()[0]

    # Average fit score
    avg_fit = cursor.execute("""
        SELECT AVG(fit_score) FROM targets WHERE person_id IS NULL AND fit_score IS NOT NULL
    """).fetchone()[0] or 0

    # New this week
    new_this_week = cursor.execute("""
        SELECT COUNT(*) FROM targets
        WHERE person_id IS NULL AND created_at >= ?
    """, [since_date]).fetchone()[0]

    # Moved forward (stage progression in last week)
    moved = cursor.execute("""
        SELECT COUNT(*) FROM audit_log
        WHERE action = 'target.moved' AND occurred_at >= ?
    """, [since_date]).fetchone()[0]

    # Stalled (contacted > 14 days ago, no reply, not moved)
    stalled = cursor.execute("""
        SELECT COUNT(DISTINCT t.id) FROM targets t
        JOIN people p ON p.firm_id = t.firm_id
        WHERE t.person_id IS NULL
        AND EXISTS(SELECT 1 FROM send_ledger s WHERE s.recipient_person_id = p.id)
        AND NOT EXISTS(SELECT 1 FROM mail_events e WHERE e.person_id = p.id AND e.direction = 'inbound' AND e.kind = 'reply')
        AND NOT EXISTS(SELECT 1 FROM audit_log a WHERE a.entity_type = 'target' AND a.entity_id = t.id AND a.occurred_at >= ?)
        AND (
            SELECT MAX(COALESCE(completed_at, reserved_at)) FROM send_ledger WHERE recipient_person_id = p.id
        ) <= datetime('now', '-14 days')
    """, [since_date]).fetchone()[0]

    return PipelineMetrics(
        total_targeted=total_targeted,
        by_stage=by_stage,
        contacted_count=contacted,
        replied_count=replied,
        meetings_count=meetings,
        committed_amount=committed,
        soft_circle_amount=soft_circle,
        avg_fit_score=round(avg_fit, 1),
        new_this_week=new_this_week,
        moved_forward=moved,
        stalled=stalled,
    )

def get_top_opportunities(conn: sqlite3.Connection, limit: int = 5) -> List[Dict]:
    """Get top pipeline opportunities by fit score and stage."""
    cursor = conn.cursor()

    query = """
    SELECT
        f.name as investor_name,
        f.investor_type as kind,
        t.stage,
        t.fit_score,
        t.expected_check_usd,
        t.owner_note as next_action,
        t.next_action_at,
        p.full_name as contact_name,
        p.title as contact_title,
        cm.value as contact_email
    FROM targets t
    JOIN firms f ON f.id = t.firm_id
    LEFT JOIN people p ON p.firm_id = f.id AND p.id = (
        SELECT id FROM people WHERE firm_id = f.id ORDER BY updated_at DESC LIMIT 1
    )
    LEFT JOIN contact_methods cm ON cm.person_id = p.id AND cm.kind = 'work_email' AND cm.is_primary = 1
    WHERE t.person_id IS NULL
    AND t.stage NOT IN ('committed', 'passed', 'term_sheet')
    ORDER BY
        CASE t.stage
            WHEN 'diligence' THEN 5
            WHEN 'partner_meeting' THEN 4
            WHEN 'meeting' THEN 3
            WHEN 'contacted' THEN 2
            WHEN 'intro_requested' THEN 1
            ELSE 0
        END DESC,
        t.fit_score DESC
    LIMIT ?
    """

    results = []
    for row in cursor.execute(query, [limit]):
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
        results.append({
            'investor': row['investor_name'],
            'kind': row['kind'],
            'stage': db_to_ui.get(row['stage'], row['stage']),
            'fit_score': row['fit_score'],
            'expected_check': row['expected_check_usd'],
            'next_action': row['next_action'],
            'next_action_at': row['next_action_at'],
            'contact': row['contact_name'],
            'contact_title': row['contact_title'],
            'contact_email': row['contact_email'],
        })
    return results

def get_activity_summary(conn: sqlite3.Connection, weeks_back: int = 1) -> Dict:
    """Get activity summary for the last N weeks."""
    cursor = conn.cursor()
    since_date = (datetime.now() - timedelta(weeks=weeks_back)).isoformat()

    # Emails sent
    sent = cursor.execute("""
        SELECT COUNT(*) FROM send_ledger
        WHERE dispatch_status = 'sent' AND completed_at >= ?
    """, [since_date]).fetchone()[0]

    # Replies received
    replies = cursor.execute("""
        SELECT COUNT(*) FROM mail_events
        WHERE direction = 'inbound' AND kind = 'reply' AND occurred_at >= ?
    """, [since_date]).fetchone()[0]

    # Bounces
    bounces = cursor.execute("""
        SELECT COUNT(*) FROM mail_events
        WHERE direction = 'inbound' AND kind IN ('bounce', 'hard_bounce') AND occurred_at >= ?
    """, [since_date]).fetchone()[0]

    # New targets added
    new_targets = cursor.execute("""
        SELECT COUNT(*) FROM targets WHERE created_at >= ? AND person_id IS NULL
    """, [since_date]).fetchone()[0]

    # Stage changes
    stage_changes = cursor.execute("""
        SELECT
            json_extract(detail_json, '$.from_stage') as from_stage,
            json_extract(detail_json, '$.to_stage') as to_stage,
            COUNT(*) as count
        FROM audit_log
        WHERE action = 'target.moved' AND occurred_at >= ?
        GROUP BY from_stage, to_stage
    """, [since_date]).fetchall()

    return {
        'emails_sent': sent,
        'replies_received': replies,
        'bounces': bounces,
        'reply_rate': round(replies / sent * 100, 1) if sent > 0 else 0,
        'bounce_rate': round(bounces / sent * 100, 1) if sent > 0 else 0,
        'new_targets': new_targets,
        'stage_changes': [
            {'from': row['from_stage'], 'to': row['to_stage'], 'count': row['count']}
            for row in stage_changes
        ],
    }

def generate_report(metrics: PipelineMetrics, opportunities: List[Dict], activity: Dict, week_start: str) -> str:
    """Generate markdown report."""
    lines = []
    lines.append(f"# Weekly Fundraising Review — Week of {week_start}")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")

    # Executive Summary
    lines.append("## 📊 Executive Summary")
    lines.append("")
    lines.append(f"- **Total Targeted Investors:** {metrics.total_targeted}")
    lines.append(f"- **Contacted:** {metrics.contacted_count} | **Replied:** {metrics.replied_count} | **Reply Rate:** {activity['reply_rate']}%")
    lines.append(f"- **Meetings This Week:** {metrics.meetings_count}")
    lines.append(f"- **Committed:** ${metrics.committed_amount:,} | **Soft Circle:** ${metrics.soft_circle_amount:,}")
    lines.append(f"- **Avg Fit Score:** {metrics.avg_fit_score}/100")
    lines.append(f"- **New Targets Added:** {metrics.new_this_week} | **Moved Forward:** {metrics.moved_forward} | **Stalled:** {metrics.stalled}")
    lines.append("")

    # Pipeline by Stage
    lines.append("## 🎯 Pipeline by Stage")
    lines.append("")
    stage_order = ['researching', 'ready', 'intro_requested', 'contacted', 'meeting', 'diligence', 'partner_meeting', 'soft_circle', 'committed', 'passed', 'not_now']
    stage_labels = {
        'researching': '🔍 Researching',
        'ready': '✅ Ready to Contact',
        'intro_requested': '🤝 Intro Requested',
        'contacted': '📬 Contacted',
        'meeting': '🤝 Meeting',
        'diligence': '🔍 Diligence',
        'partner_meeting': '👥 Partner Meeting',
        'soft_circle': '🤝 Soft Circle',
        'committed': '✅ Committed',
        'passed': '❌ Passed',
        'not_now': '⏸️ Not Now',
    }
    for stage in stage_order:
        count = metrics.by_stage.get(stage, 0)
        if count > 0:
            lines.append(f"- {stage_labels.get(stage, stage)}: **{count}**")
    lines.append("")

    # Activity
    lines.append("## 📈 Activity This Week")
    lines.append("")
    lines.append(f"- **Emails Sent:** {activity['emails_sent']}")
    lines.append(f"- **Replies Received:** {activity['replies_received']} ({activity['reply_rate']}% reply rate)")
    lines.append(f"- **Bounces:** {activity['bounces']} ({activity['bounce_rate']}% bounce rate)")
    lines.append(f"- **New Targets Added:** {activity['new_targets']}")
    if activity['stage_changes']:
        lines.append("- **Stage Progressions:**")
        for change in activity['stage_changes']:
            lines.append(f"  - {change['from']} → {change['to']}: {change['count']}")
    lines.append("")

    # Top Opportunities
    lines.append("## 🎯 Top Opportunities")
    lines.append("")
    if opportunities:
        for i, opp in enumerate(opportunities, 1):
            check_str = f"${opp['expected_check']:,}" if opp['expected_check'] else "TBD"
            lines.append(f"{i}. **{opp['investor']}** ({opp['kind']}) — {opp['stage'].replace('_', ' ').title()}")
            lines.append(f"   - Fit Score: {opp['fit_score']}/100 | Expected Check: {check_str}")
            lines.append(f"   - Contact: {opp['contact'] or 'TBD'} ({opp['contact_title'] or 'N/A'}) — {opp['contact_email'] or 'No email'}")
            if opp['next_action']:
                lines.append(f"   - Next Action: {opp['next_action']}")
            if opp['next_action_at']:
                lines.append(f"   - Due: {opp['next_action_at'][:10]}")
            lines.append("")
    else:
        lines.append("No active opportunities in pipeline.")
    lines.append("")

    # Recommendations
    lines.append("## 💡 Recommendations")
    lines.append("")
    if metrics.stalled > 0:
        lines.append(f"- **{metrics.stalled} investors stalled** (>14 days no reply). Send final follow-up or move to 'not_now'.")
    if metrics.contacted_count > 0 and activity['reply_rate'] < 20:
        lines.append(f"- **Low reply rate ({activity['reply_rate']}%)**. Review templates, targeting, or try warm intros.")
    if metrics.new_this_week < 3:
        lines.append(f"- **Only {metrics.new_this_week} new targets added**. Accelerate investor research (target 5-10/week).")
    if metrics.meetings_count == 0:
        lines.append("- **No meetings this week**. Focus on converting 'ready' to 'contacted' and booking intros.")
    if metrics.committed_amount == 0 and metrics.soft_circle_amount == 0:
        lines.append("- **No commitments yet**. Ensure design partners are converting to paid pilots.")
    lines.append("")

    # Next Week Focus
    lines.append("## 🎯 Next Week Focus")
    lines.append("")
    lines.append("1. [ ] Send follow-ups for all 'contacted' stage investors (Day 4-5 and Day 10-12 cadence)")
    lines.append("2. [ ] Book meetings for 'intro_requested' and 'ready' stage")
    lines.append("3. [ ] Add 5-10 new qualified targets to pipeline")
    lines.append("4. [ ] Update pitch materials based on feedback")
    lines.append("5. [ ] Review and advance diligence-stage conversations")
    lines.append("")

    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description='Generate weekly fundraising review from Outreachr vault')
    parser.add_argument('--vault', required=True, help='Path to Outreachr SQLite vault')
    parser.add_argument('--output', help='Output file path (default: stdout)')
    parser.add_argument('--weeks', type=int, default=1, help='Weeks to look back (default: 1)')

    args = parser.parse_args()

    vault_path = Path(args.vault).expanduser()
    if not vault_path.exists():
        print(f"❌ Vault not found: {vault_path}")
        return 1

    conn = connect_vault(str(vault_path))

    try:
        week_start = (datetime.now() - timedelta(days=datetime.now().weekday())).strftime('%Y-%m-%d')
        metrics = get_pipeline_metrics(conn, args.weeks)
        opportunities = get_top_opportunities(conn, 5)
        activity = get_activity_summary(conn, args.weeks)

        report = generate_report(metrics, opportunities, activity, week_start)

        if args.output:
            Path(args.output).write_text(report)
            print(f"✅ Report written to {args.output}")
        else:
            print(report)

    finally:
        conn.close()

    return 0

if __name__ == '__main__':
    exit(main())