from __future__ import annotations

import csv
import io
import sqlite3
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse

from .config import MAX_RADIUS_KM
from .database import get_db, initialize_database
from .schemas import LeadCreate, LeadUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="TOMDOM CORE API",
    version="0.1.0",
    description="Local-first business backend for TOMDOM. Lead records are restricted to the configured service radius.",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "tomdom-core"}


@app.get("/api/v1/leads")
def list_leads(
    status: str | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: sqlite3.Connection = Depends(get_db),
):
    sql = "SELECT * FROM leads WHERE distance_km <= ?"
    params: list[object] = [MAX_RADIUS_KM]
    if status:
        sql += " AND status = ?"
        params.append(status)
    if search:
        sql += " AND (title LIKE ? OR description LIKE ? OR location LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])
    sql += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    rows = db.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/v1/leads", status_code=201)
def create_lead(payload: LeadCreate, db: sqlite3.Connection = Depends(get_db)):
    if payload.distance_km > MAX_RADIUS_KM:
        raise HTTPException(
            status_code=422,
            detail=f"Lead is outside the TOMDOM service radius ({MAX_RADIUS_KM:g} km).",
        )
    data = payload.model_dump(mode="json")
    data["source_url"] = str(payload.source_url)
    try:
        cursor = db.execute(
            """
            INSERT INTO leads
            (title, description, location, distance_km, source_name, source_url,
             deadline, contact, status, assessment)
            VALUES
            (:title, :description, :location, :distance_km, :source_name, :source_url,
             :deadline, :contact, :status, :assessment)
            """,
            data,
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        if "source_url" in str(exc):
            raise HTTPException(status_code=409, detail="This source URL is already registered.") from exc
        raise HTTPException(status_code=422, detail="Lead data violates a database constraint.") from exc
    return dict(db.execute("SELECT * FROM leads WHERE id = ?", (cursor.lastrowid,)).fetchone())


@app.get("/api/v1/leads/{lead_id}")
def get_lead(lead_id: int, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute(
        "SELECT * FROM leads WHERE id = ? AND distance_km <= ?",
        (lead_id, MAX_RADIUS_KM),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Lead not found.")
    return dict(row)


@app.patch("/api/v1/leads/{lead_id}")
def update_lead(lead_id: int, payload: LeadUpdate, db: sqlite3.Connection = Depends(get_db)):
    changes = payload.model_dump(exclude_unset=True, mode="json")
    if not changes:
        raise HTTPException(status_code=400, detail="No changes supplied.")
    if "distance_km" in changes and changes["distance_km"] is not None:
        if changes["distance_km"] > MAX_RADIUS_KM:
            raise HTTPException(status_code=422, detail="Lead is outside the TOMDOM service radius.")
    if "source_name" in changes and changes["source_name"] is None:
        raise HTTPException(status_code=422, detail="Source name cannot be null.")
    assignments = ", ".join(f"{key} = ?" for key in changes)
    values = list(changes.values())
    values.extend([lead_id, MAX_RADIUS_KM])
    cursor = db.execute(
        f"UPDATE leads SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND distance_km <= ?",
        values,
    )
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Lead not found.")
    return dict(db.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone())


@app.get("/api/v1/leads-export.csv")
def export_leads(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        "SELECT * FROM leads WHERE distance_km <= ? ORDER BY created_at DESC",
        (MAX_RADIUS_KM,),
    ).fetchall()
    output = io.StringIO()
    columns = [
        "id", "title", "description", "location", "distance_km", "source_name",
        "source_url", "deadline", "contact", "status", "assessment", "created_at", "updated_at"
    ]
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows([dict(row) for row in rows])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="tomdom-leads.csv"'},
    )
