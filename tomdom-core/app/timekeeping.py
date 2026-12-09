from __future__ import annotations

import csv
import io
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, time
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator

router = APIRouter(prefix="/api", tags=["ewidencja czasu pracy"])
DB_PATH = Path(os.getenv("TOMDOM_DB_PATH", "./data/tomdom.sqlite3"))


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


@contextmanager
def db_conn():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_timekeeping_db() -> None:
    with db_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS time_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                site_name TEXT NOT NULL,
                work_date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                break_minutes INTEGER NOT NULL DEFAULT 0 CHECK(break_minutes >= 0),
                hours REAL NOT NULL CHECK(hours >= 0),
                notes TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK(status IN ('pending','approved','rejected')),
                rejection_reason TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                approved_at TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_time_entries_date ON time_entries(work_date DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_time_entries_employee ON time_entries(employee_name, work_date DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_time_entries_site ON time_entries(site_name, work_date DESC)")


class TimeEntryCreate(BaseModel):
    employee_name: str = Field(min_length=2, max_length=120)
    site_name: str = Field(min_length=2, max_length=200)
    work_date: date
    start_time: str
    end_time: str
    break_minutes: int = Field(default=0, ge=0, le=600)
    notes: str = Field(default="", max_length=4000)

    @field_validator("start_time", "end_time")
    @classmethod
    def validate_time(cls, value: str) -> str:
        try:
            parsed = time.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("Godzina musi być w formacie HH:MM.") from exc
        return parsed.strftime("%H:%M")


class TimeEntryStatus(BaseModel):
    status: Literal["approved", "rejected"]
    rejection_reason: str = Field(default="", max_length=1000)


def calculate_hours(start: str, end: str, break_minutes: int) -> float:
    if start == end:
        raise HTTPException(status_code=422, detail="Godzina rozpoczęcia i zakończenia nie mogą być identyczne.")
    start_dt = datetime.combine(date.today(), time.fromisoformat(start))
    end_dt = datetime.combine(date.today(), time.fromisoformat(end))
    if end_dt < start_dt:
        # Obsługa zmiany nocnej, np. 22:00–06:00.
        from datetime import timedelta
        end_dt += timedelta(days=1)
    duration_minutes = int((end_dt - start_dt).total_seconds() // 60)
    if break_minutes >= duration_minutes:
        raise HTTPException(status_code=422, detail="Przerwa musi być krótsza niż cały czas zmiany.")
    return round((duration_minutes - break_minutes) / 60, 2)


def row_dict(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["hours"] = round(float(item["hours"]), 2)
    return item


@router.post("/time-entries", status_code=201)
def create_time_entry(payload: TimeEntryCreate):
    hours = calculate_hours(payload.start_time, payload.end_time, payload.break_minutes)
    with db_conn() as conn:
        cursor = conn.execute(
            """INSERT INTO time_entries
            (employee_name, site_name, work_date, start_time, end_time, break_minutes, hours, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (payload.employee_name.strip(), payload.site_name.strip(), payload.work_date.isoformat(),
             payload.start_time, payload.end_time, payload.break_minutes, hours, payload.notes.strip()),
        )
        row = conn.execute("SELECT * FROM time_entries WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return row_dict(row)


@router.get("/time-entries")
def list_time_entries(
    employee: str | None = Query(default=None, max_length=120),
    site: str | None = Query(default=None, max_length=200),
    date_from: date | None = None,
    date_to: date | None = None,
    status: Literal["pending", "approved", "rejected"] | None = None,
    limit: int = Query(default=300, ge=1, le=1000),
):
    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=422, detail="Data początkowa nie może być późniejsza niż końcowa.")
    sql = "SELECT * FROM time_entries WHERE 1=1"
    params: list[object] = []
    if employee:
        sql += " AND employee_name = ?"
        params.append(employee)
    if site:
        sql += " AND site_name = ?"
        params.append(site)
    if date_from:
        sql += " AND work_date >= ?"
        params.append(date_from.isoformat())
    if date_to:
        sql += " AND work_date <= ?"
        params.append(date_to.isoformat())
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY work_date DESC, start_time DESC, id DESC LIMIT ?"
    params.append(limit)
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [row_dict(row) for row in rows]


@router.get("/time-entries/summary")
def time_entries_summary(
    employee: str | None = Query(default=None, max_length=120),
    date_from: date | None = None,
    date_to: date | None = None,
):
    sql = """SELECT employee_name, COUNT(*) AS entries,
             ROUND(SUM(hours), 2) AS total_hours,
             ROUND(SUM(CASE WHEN status='approved' THEN hours ELSE 0 END), 2) AS approved_hours
             FROM time_entries WHERE 1=1"""
    params: list[object] = []
    if employee:
        sql += " AND employee_name = ?"
        params.append(employee)
    if date_from:
        sql += " AND work_date >= ?"
        params.append(date_from.isoformat())
    if date_to:
        sql += " AND work_date <= ?"
        params.append(date_to.isoformat())
    sql += " GROUP BY employee_name ORDER BY employee_name"
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


@router.patch("/time-entries/{entry_id}/status")
def update_time_entry_status(entry_id: int, payload: TimeEntryStatus):
    if payload.status == "rejected" and not payload.rejection_reason.strip():
        raise HTTPException(status_code=422, detail="Podaj powód odrzucenia wpisu.")
    approved_at = datetime.now().astimezone().isoformat() if payload.status == "approved" else None
    with connect() as conn:
        cursor = conn.execute(
            """UPDATE time_entries SET status=?, rejection_reason=?, approved_at=?,
               updated_at=CURRENT_TIMESTAMP WHERE id=?""",
            (payload.status, payload.rejection_reason.strip(), approved_at, entry_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Nie znaleziono wpisu godzin.")
        row = conn.execute("SELECT * FROM time_entries WHERE id=?", (entry_id,)).fetchone()
    return row_dict(row)


@router.get("/time-entries.csv")
def export_time_entries(
    date_from: date | None = None,
    date_to: date | None = None,
):
    sql = "SELECT id, employee_name, site_name, work_date, start_time, end_time, break_minutes, hours, notes, status, rejection_reason, created_at, updated_at FROM time_entries WHERE 1=1"
    params: list[object] = []
    if date_from:
        sql += " AND work_date >= ?"
        params.append(date_from.isoformat())
    if date_to:
        sql += " AND work_date <= ?"
        params.append(date_to.isoformat())
    sql += " ORDER BY work_date DESC, employee_name"
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    output = io.StringIO()
    columns = ["id", "employee_name", "site_name", "work_date", "start_time", "end_time",
               "break_minutes", "hours", "notes", "status", "rejection_reason", "created_at", "updated_at"]
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows([dict(row) for row in rows])
    return Response(
        content="\ufeff" + output.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="tomdom_godziny_pracy.csv"'},
    )
