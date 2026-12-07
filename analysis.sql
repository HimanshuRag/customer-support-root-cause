CREATE TABLE tickets (
    ticket_id INTEGER PRIMARY KEY,
    case_id INTEGER NOT NULL,
    opened_at TEXT NOT NULL,
    reason TEXT NOT NULL,
    resolved INTEGER NOT NULL CHECK (resolved IN (0, 1)),
    escalated INTEGER NOT NULL CHECK (escalated IN (0, 1))
);
CREATE INDEX tickets_case_time ON tickets (case_id, opened_at);

-- Reserve the last seven days for follow-up.
CREATE VIEW case_metrics AS
WITH ordered AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY case_id ORDER BY opened_at, ticket_id
    ) AS contact_number
    FROM tickets
), eligible AS (
    SELECT * FROM ordered
    WHERE contact_number = 1 AND opened_at < '2026-04-24'
)
SELECT first.case_id, first.reason,
       COUNT(later.ticket_id) AS repeat_tickets,
       CASE WHEN COUNT(later.ticket_id) > 0 THEN 1 ELSE 0 END AS repeated,
       CASE WHEN first.resolved = 1 AND first.escalated = 0
                  AND COUNT(later.ticket_id) = 0 THEN 1 ELSE 0 END AS first_contact_resolution,
       MAX(first.escalated, COALESCE(MAX(later.escalated), 0)) AS escalated
FROM eligible AS first
LEFT JOIN ordered AS later
    ON later.case_id = first.case_id AND later.contact_number > 1
    AND julianday(later.opened_at) - julianday(first.opened_at) <= 7
GROUP BY first.case_id, first.reason, first.resolved, first.escalated;

CREATE VIEW reason_metrics AS
WITH totals AS (
    SELECT reason, COUNT(*) AS cases, SUM(repeated) AS repeated_cases,
           SUM(repeat_tickets) AS repeat_tickets,
           SUM(first_contact_resolution) AS first_contact_resolutions,
           SUM(escalated) AS escalated_cases
    FROM case_metrics
    GROUP BY reason
)
SELECT *,
       ROUND(100.0 * repeated_cases / cases, 1) AS repeat_rate_pct,
       ROUND(100.0 * first_contact_resolutions / cases, 1) AS fcr_pct,
       ROUND(100.0 * escalated_cases / cases, 1) AS escalation_rate_pct,
       DENSE_RANK() OVER (ORDER BY repeated_cases DESC) AS repeat_volume_rank
FROM totals;
