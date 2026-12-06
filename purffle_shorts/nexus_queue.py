"""Fila SQLite local da Operação 001."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

LEASE_SECONDS = 3600
ATTEMPTS = 3

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY, digest TEXT NOT NULL UNIQUE, bundle TEXT NOT NULL,
    state TEXT NOT NULL DEFAULT 'pending', available REAL NOT NULL,
    attempt INTEGER NOT NULL DEFAULT 0, lease_until REAL, token TEXT,
    output TEXT, error TEXT
);
CREATE TABLE IF NOT EXISTS events (
    seq INTEGER PRIMARY KEY, job_id TEXT NOT NULL REFERENCES jobs(id),
    at REAL NOT NULL, event TEXT NOT NULL, detail TEXT
);
"""


class Queue:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self.transaction() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    @staticmethod
    def event(db, job_id, now, event, detail=None):
        db.execute("INSERT INTO events(job_id, at, event, detail) VALUES (?, ?, ?, ?)",
                   (job_id, now, event, detail))

    def enqueue(self, bundle, available):
        payload = json.dumps(bundle, sort_keys=True, ensure_ascii=False, allow_nan=False)
        digest = hashlib.sha256(payload.encode()).hexdigest()
        with self.transaction() as db:
            prior = db.execute("SELECT id FROM jobs WHERE digest=?", (digest,)).fetchone()
            if prior:
                return prior["id"]
            job_id = uuid.uuid4().hex
            db.execute("INSERT INTO jobs(id, digest, bundle, available) VALUES (?, ?, ?, ?)",
                       (job_id, digest, payload, available))
            self.event(db, job_id, time.time(), "enqueued")
            return job_id

    def claim(self, now):
        with self.transaction() as db:
            expired = db.execute("SELECT id, attempt FROM jobs WHERE state='running' AND lease_until <= ?",
                                 (now,)).fetchall()
            for job in expired:
                state = "failed" if job["attempt"] >= ATTEMPTS else "pending"
                db.execute("""UPDATE jobs SET state=?, token=NULL, lease_until=NULL, error='lease expired'
                              WHERE id=?""", (state, job["id"]))
                self.event(db, job["id"], now, "expired", state)
            job = db.execute("""SELECT id, bundle, attempt FROM jobs WHERE state='pending' AND available <= ?
                                ORDER BY available, rowid LIMIT 1""", (now,)).fetchone()
            if not job:
                return None
            token = uuid.uuid4().hex
            db.execute("""UPDATE jobs SET state='running', attempt=attempt+1, token=?, lease_until=?
                          WHERE id=?""", (token, now + LEASE_SECONDS, job["id"]))
            self.event(db, job["id"], now, "claimed", str(job["attempt"] + 1))
            return {**job, "attempt": job["attempt"] + 1, "token": token}

    def finish(self, job, now, *, output=None, error=None):
        state = "simulated" if error is None else ("failed" if job["attempt"] >= ATTEMPTS else "pending")
        available = now + (60 * 2 ** (job["attempt"] - 1) if state == "pending" else 0)
        with self.transaction() as db:
            updated = db.execute("""UPDATE jobs SET state=?, available=?, token=NULL, lease_until=NULL,
                                    output=?, error=? WHERE id=? AND token=? AND lease_until > ?""",
                                 (state, available, output, error, job["id"], job["token"], now))
            if updated.rowcount:
                self.event(db, job["id"], now, state, error)
            return bool(updated.rowcount)

    def retry(self, job_id, now):
        with self.transaction() as db:
            updated = db.execute("""UPDATE jobs SET state='pending', attempt=0, available=?, error=NULL
                                    WHERE id=? AND state='failed'""", (now, job_id))
            if not updated.rowcount:
                raise ValueError("Apenas trabalhos em failed podem ser recolocados na fila.")
            self.event(db, job_id, now, "retried")

    def status(self):
        with self.transaction() as db:
            return {
                "jobs": [dict(row) for row in db.execute(
                    "SELECT id, state, available, attempt, output, error FROM jobs ORDER BY rowid")],
                "events": [dict(row) for row in db.execute("SELECT * FROM events ORDER BY seq")],
            }
