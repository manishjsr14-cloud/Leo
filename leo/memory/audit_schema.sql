-- The audit log's table, kept apart from schema.sql so leo/memory/audit_upgrade.py
-- can rebuild an older audit_log with it. Applied by leo/memory/store.py.

-- Audit log (M2.5, the user's rule): one append-only row per pending action that
-- was approved, rejected, dropped or expired (leo/memory/audit.py). kind: approve, choose
-- or offer; outcome: approved, rejected, dropped or expired
-- (the follow-up on how a pending action ends); calls: the tool calls with
-- their ids, as JSON; answer: the user's message that decided it.
CREATE TABLE IF NOT EXISTS audit_log (
    id      INTEGER PRIMARY KEY,
    at      TEXT    NOT NULL,
    kind    TEXT    NOT NULL,
    outcome TEXT    NOT NULL CHECK (outcome IN ('approved', 'rejected', 'dropped', 'expired')),
    calls   TEXT    NOT NULL,
    answer  TEXT    NOT NULL
);
CREATE TRIGGER IF NOT EXISTS audit_log_no_update BEFORE UPDATE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS audit_log_no_delete BEFORE DELETE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
