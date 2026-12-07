"""Generate synthetic tickets and reproduce the SQLite case study."""
import csv
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCENARIOS = {
    'Refund status': (0.36, 0.11, 0.66),
    'Late delivery': (0.21, 0.17, 0.78),
    'Missing item': (0.15, 0.08, 0.84),
    'Payment error': (0.12, 0.13, 0.81),
    'Account access': (0.07, 0.04, 0.94),
}


def demo_tickets():
    rng = random.Random(42)
    start = datetime(2026, 4, 1)
    ticket_id = 0
    for case_id in range(1, 2401):
        opened = start + timedelta(hours=rng.randrange(30 * 24))
        reason = rng.choice(list(SCENARIOS))
        repeat_prob, escalation_prob, resolve_prob = SCENARIOS[reason]
        ticket_id += 1
        yield (ticket_id, case_id, opened.isoformat(' '), reason,
               int(rng.random() < resolve_prob), int(rng.random() < escalation_prob))
        if rng.random() < repeat_prob:
            follow_up = opened + timedelta(hours=rng.randrange(1, 169))
            if follow_up < datetime(2026, 5, 1):
                ticket_id += 1
                yield (ticket_id, case_id, follow_up.isoformat(' '), reason,
                       1, int(rng.random() < escalation_prob))


def main():
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=True)
    with sqlite3.connect(':memory:') as db:
        db.row_factory = sqlite3.Row
        db.executescript((ROOT / 'analysis.sql').read_text(encoding='ascii'))
        db.executemany('INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)', demo_tickets())
        query = db.execute('SELECT * FROM reason_metrics ORDER BY repeat_volume_rank, reason')
        rows = query.fetchall()
        with (reports / 'reason_metrics.csv').open('w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(column[0] for column in query.description)
            writer.writerows(rows)
        total, repeats, resolved, escalated = db.execute(
            'SELECT COUNT(*), SUM(repeated), SUM(first_contact_resolution), SUM(escalated) '
            'FROM case_metrics'
        ).fetchone()
        top = rows[0]
        escalation_leader = max(rows, key=lambda row: row['escalated_cases'])

    report = (
        '# Customer support findings\n\n'
        f'Among {total:,} eligible cases, {repeats} ({repeats/total:.1%}) had a repeat contact '
        f'within seven days, {resolved/total:.1%} met the '
        f'first-contact resolution definition, and {escalated/total:.1%} escalated.\n\n'
        f"**{top['reason']}** generated {top['repeated_cases']} repeat-contact cases "
        f"({top['repeated_cases']/repeats:.1%} of all repeat-contact cases). "
        f"Its repeat rate was {top['repeat_rate_pct']:.1f}%. "
        f"**{escalation_leader['reason']}** had the largest escalation volume "
        f"({escalation_leader['escalated_cases']} cases).\n\n"
        'Review refund-status transcripts to check whether customers lack a clear timeline. '
        'If confirmed, pilot proactive refund updates with a clear expected date. '
        'Compare the seven-day repeat-contact rate against a control group, track escalation '
        'rate and customer satisfaction, and allow a full week after enrolment closes.\n\n'
        'These patterns come from fictional tickets and probabilities set by the generator. '
        'The analysis prioritises categories for investigation. A real root cause requires '
        'evidence from transcripts and the actual refund workflow.\n'
    )
    (reports / 'findings.md').write_text(report, encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()
