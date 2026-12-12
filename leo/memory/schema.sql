-- Leo's SQLite tables (architecture section 7). Applied by leo/memory/store.py.
-- Only the tables used so far; later tasks add theirs here.
-- Times are ISO 8601 text with the time zone, for example 2026-11-13T18:05:00+05:30.

CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY,
    title      TEXT    NOT NULL CHECK (length(title) > 0),
    done       INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),
    created_at TEXT    NOT NULL,
    done_at    TEXT
);

CREATE TABLE IF NOT EXISTS notes (
    id         INTEGER PRIMARY KEY,
    text       TEXT    NOT NULL CHECK (length(text) > 0),
    created_at TEXT    NOT NULL
);

-- Long-term memory (M2.3, section 7): one ACTIVE lasting fact or preference per
-- subject, in the user's own words. A new fact on the same subject replaces the old
-- one, which is kept as inactive history (active = 0, replaced_by = the new id), so
-- a wrong replacement can be undone (M2.3 fix round).
-- Only the user's own messages become memories (section 14.7): source is always 'user'.
-- The vectors of active memories are in the vec0 table vec_memories (rowid = memories.id).
CREATE TABLE IF NOT EXISTS memories (
    id          INTEGER PRIMARY KEY,
    subject     TEXT    NOT NULL CHECK (length(subject) > 0),
    text        TEXT    NOT NULL CHECK (length(text) > 0),
    language    TEXT    NOT NULL,
    source      TEXT    NOT NULL DEFAULT 'user' CHECK (source = 'user'),
    active      INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
    replaced_by INTEGER REFERENCES memories (id),
    created_at  TEXT    NOT NULL,
    updated_at  TEXT    NOT NULL
);
-- M2.3b: several active memories may share a subject; the M2.3 unique index goes.
DROP INDEX IF EXISTS memories_one_active_subject;

-- Reminders (M2.7, the user's choice: a table here, not Radicale). due_at is IST
-- ISO text. The scheduler (leo/reminders/scheduler.py) claims a due reminder by
-- setting claimed_at in one UPDATE ... WHERE claimed_at IS NULL, so it fires at
-- most once, then sets notified_at when the notifier has returned. A row that is
-- claimed but never notified was lost (a crash in between; a known limit).
-- late = 1 when it fired more than reminders.late_after_seconds after due_at.
-- A cancelled reminder (approved delete_reminder) is deleted; the audit log keeps it.
CREATE TABLE IF NOT EXISTS reminders (
    id          INTEGER PRIMARY KEY,
    text        TEXT    NOT NULL CHECK (length(text) > 0),
    due_at      TEXT    NOT NULL,
    created_at  TEXT    NOT NULL,
    claimed_at  TEXT,
    notified_at TEXT,
    late        INTEGER NOT NULL DEFAULT 0 CHECK (late IN (0, 1))
);

-- Contacts with birthdays (M2.9, section 9.3). One row per person (the name is
-- unique, case ignored, so a person never gets a second birthday series);
-- event_uid is the Leo-marked yearly series in Radicale (X-LEO-KIND:birthday).
CREATE TABLE IF NOT EXISTS contacts (
    id         INTEGER PRIMARY KEY,
    name       TEXT    NOT NULL CHECK (length(name) > 0),
    day        INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31),
    month      INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    year       INTEGER,
    event_uid  TEXT    NOT NULL,
    created_at TEXT    NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS contacts_one_name ON contacts (lower(name));

-- Which reminders belong to a birthday (M2.9): occurrence is the birthday's
-- date that year, kind 'eve' (the day before) or 'day'. One of each per
-- occurrence, so the yearly roll (leo/reminders/birthday_roll.py) sets next
-- year's pair exactly once. delete_birthday removes a birthday's rows; a reminder
-- cancelled through the reminder path leaves its row (a known limit).
CREATE TABLE IF NOT EXISTS birthday_reminders (
    reminder_id INTEGER PRIMARY KEY,
    contact_id  INTEGER NOT NULL,
    occurrence  TEXT    NOT NULL,
    kind        TEXT    NOT NULL CHECK (kind IN ('eve', 'day')),
    UNIQUE (contact_id, occurrence, kind)
);

-- Phone pushes handed to ntfy (M2.8, leo/reminders/push_sync.py): one row per
-- delayed message ntfy holds for a reminder. sequence_id is the reminder's id
-- and creation time (ids can be reused after a delete), so a new publish with
-- it replaces the pending message and a DELETE cancels it. No foreign key: the
-- row of a deleted reminder stays until its push is cancelled; a row whose
-- deliver_at has passed is dropped (ntfy has delivered it).
CREATE TABLE IF NOT EXISTS reminder_pushes (
    sequence_id TEXT    PRIMARY KEY,
    reminder_id INTEGER NOT NULL,
    deliver_at  TEXT    NOT NULL,
    sent_at     TEXT    NOT NULL
);
