from __future__ import annotations

import csv
import io
import math
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, HttpUrl

from .timekeeping import init_timekeeping_db, router as timekeeping_router

load_dotenv()

APP_NAME = "TOMDOM CORE"
DB_PATH = Path(os.getenv("TOMDOM_DB_PATH", "./data/tomdom.sqlite3"))
API_TOKEN = os.getenv("TOMDOM_API_TOKEN", "")
BASE_LAT = float(os.getenv("TOMDOM_BASE_LAT", "54.2530"))
BASE_LON = float(os.getenv("TOMDOM_BASE_LON", "20.8080"))
MAX_RADIUS_KM = float(os.getenv("TOMDOM_MAX_RADIUS_KM", "20"))


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


@contextmanager
def db() -> Any:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL UNIQUE,
            location TEXT NOT NULL DEFAULT '',
            latitude REAL,
            longitude REAL,
            distance_km REAL,
            deadline TEXT,
            contact TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'new',
            decision TEXT NOT NULL DEFAULT 'WARUNKOWE',
            decision_reason TEXT NOT NULL DEFAULT 'Wymaga weryfikacji',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_leads_deadline ON leads(deadline)")


def require_auth(authorization: str | None = Header(default=None)) -> None:
    if not API_TOKEN or API_TOKEN == "replace-with-a-long-random-secret":
        raise HTTPException(status_code=503, detail="Serwer nie jest skonfigurowany. Ustaw TOMDOM_API_TOKEN w pliku .env.")
    scheme, _, supplied = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not secrets.compare_digest(supplied, API_TOKEN):
        raise HTTPException(status_code=401, detail="Brak poprawnego tokenu dostępu.")


class LeadIn(BaseModel):
    title: str = Field(min_length=3, max_length=300)
    description: str = Field(default="", max_length=12000)
    source_name: str = Field(min_length=2, max_length=200)
    source_url: HttpUrl
    location: str = Field(default="", max_length=500)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    deadline: str | None = Field(default=None, max_length=80)
    contact: str = Field(default="", max_length=1000)


class LeadStatus(BaseModel):
    status: str = Field(pattern="^(new|verified|contacted|offer_sent|won|lost|archived)$")


def assess_lead(data: LeadIn) -> tuple[float | None, str, str]:
    if data.latitude is None or data.longitude is None:
        return None, "WARUNKOWE", "Brak współrzędnych. Nie można potwierdzić limitu 20 km."
    distance = distance_km(BASE_LAT, BASE_LON, data.latitude, data.longitude)
    if distance > MAX_RADIUS_KM:
        raise HTTPException(status_code=422, detail=f"Zlecenie poza dozwolonym obszarem: {distance:.1f} km od Bartoszyc (limit {MAX_RADIUS_KM:.0f} km).")
    if data.deadline:
        try:
            due = datetime.fromisoformat(data.deadline.replace("Z", "+00:00"))
            if due.tzinfo is None:
                due = due.replace(tzinfo=timezone.utc)
            if due < datetime.now(timezone.utc):
                return distance, "NO-GO", "Termin składania ofert już minął."
        except ValueError:
            return distance, "WARUNKOWE", "Termin ma niejednoznaczny format i wymaga sprawdzenia."
    return distance, "GO", f"Lokalizacja mieści się w limicie ({distance:.1f} km). Wymagana ręczna ocena zakresu, terminu i rentowności."


app = FastAPI(title=APP_NAME, version="0.2.0", description="Lokalny backend TOMDOM. Dostęp do danych wymaga tokenu Bearer.")
app.include_router(timekeeping_router, dependencies=[Depends(require_auth)])


@app.on_event("startup")
def startup() -> None:
    init_db()
    init_timekeeping_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": APP_NAME, "time": utc_now()}


@app.get("/api/leads", dependencies=[Depends(require_auth)])
def list_leads(status: str | None = None, limit: int = Query(default=100, ge=1, le=500)) -> list[dict[str, Any]]:
    with db() as conn:
        if status:
            rows = conn.execute("SELECT * FROM leads WHERE status=? ORDER BY created_at DESC LIMIT ?", (status, limit)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM leads ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/leads", status_code=201, dependencies=[Depends(require_auth)])
def create_lead(lead: LeadIn) -> dict[str, Any]:
    distance, decision, reason = assess_lead(lead)
    now = utc_now()
    try:
        with db() as conn:
            cur = conn.execute("""
            INSERT INTO leads (title, description, source_name, source_url, location, latitude, longitude,
                distance_km, deadline, contact, status, decision, decision_reason, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', ?, ?, ?, ?)
            """, (lead.title, lead.description, lead.source_name, str(lead.source_url), lead.location,
                  lead.latitude, lead.longitude, distance, lead.deadline, lead.contact, decision, reason, now, now))
            row = conn.execute("SELECT * FROM leads WHERE id=?", (cur.lastrowid,)).fetchone()
            return dict(row)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="To źródło zlecenia jest już zapisane (duplikat URL).")


@app.patch("/api/leads/{lead_id}/status", dependencies=[Depends(require_auth)])
def update_status(lead_id: int, body: LeadStatus) -> dict[str, Any]:
    with db() as conn:
        cur = conn.execute("UPDATE leads SET status=?, updated_at=? WHERE id=?", (body.status, utc_now(), lead_id))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Nie znaleziono zlecenia.")
        return dict(conn.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone())


@app.get("/api/leads.csv", dependencies=[Depends(require_auth)])
def export_leads() -> Response:
    with db() as conn:
        rows = conn.execute("SELECT * FROM leads ORDER BY created_at DESC").fetchall()
    output = io.StringIO()
    if rows:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows([dict(row) for row in rows])
    return Response(content="\ufeff" + output.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": "attachment; filename=tomdom_leads.csv"})


@app.get("/api/config", dependencies=[Depends(require_auth)])
def public_config() -> dict[str, Any]:
    return {"base": "Bartoszyce", "max_radius_km": MAX_RADIUS_KM, "distance_method": "Haversine (w linii prostej)",
            "note": "Współrzędne punktu bazowego są konfigurowalne. Brak współrzędnych leada oznacza status WARUNKOWE."}


@app.get("/")
def dashboard() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")
