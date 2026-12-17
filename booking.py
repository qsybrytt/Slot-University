"""AI 3. Only this module writes appointments."""
import os
import sqlite3
from contextlib import closing
from manager import check, Invalid


def connect():
    db = sqlite3.connect(os.getenv("DB_PATH", "appointments.db"), timeout=10)
    db.row_factory = sqlite3.Row
    return db


def init():
    with closing(connect()) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS appointments(
          id INTEGER PRIMARY KEY, customer TEXT NOT NULL, date TEXT NOT NULL,
          time TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Booked'
          CHECK(status IN ('Booked','Cancelled')));
        CREATE UNIQUE INDEX IF NOT EXISTS one_active
        ON appointments(date,time) WHERE status='Booked';
        """)


def records(db):
    return [dict(r) for r in db.execute("SELECT * FROM appointments ORDER BY date,time,id")]


def run(action, payload, now=None):
    with closing(connect()) as db, db:
        if action == "list":
            return {"rows": records(db)}
        if action not in ("check", "book", "cancel", "reschedule"):
            raise Invalid("Unknown action")
        # Lock before the final availability check. A preview never holds a slot.
        if action != "check":
            db.execute("BEGIN IMMEDIATE")
        if action in ("cancel", "reschedule"):
            if type(payload.get("id")) is not int:
                raise Invalid("Expected numeric id")
            row = db.execute("SELECT * FROM appointments WHERE id=? AND status='Booked'",
                             (payload["id"],)).fetchone()
            if not row:
                raise Invalid("Active appointment not found")
            if action == "cancel":
                db.execute("UPDATE appointments SET status='Cancelled' WHERE id=?", (row["id"],))
                return dict(id=row["id"], status="Cancelled")
            payload = dict(payload, customer=row["customer"])
        busy = {r["date"]+" "+r["time"] for r in records(db) if r["status"] == "Booked"}
        decision = check(payload, busy, now)
        if action == "check" or not decision["available"]:
            return decision
        if action == "book":
            cursor = db.execute("INSERT INTO appointments(customer,date,time) VALUES(:customer,:date,:time)", decision)
            ident = cursor.lastrowid
        else:
            ident = row["id"]
            db.execute("UPDATE appointments SET date=?,time=? WHERE id=?",
                       (decision["date"], decision["time"], ident))
        return dict(decision, id=ident, status="Booked")
