# TOMDOM CORE backend (MVP)

## Requirements
- Windows 10/11 or Linux
- Python 3.11+

## Start on the laptop
Open PowerShell in this directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:TOMDOM_DB_PATH = ".\data\tomdom.sqlite3"
$env:TOMDOM_MAX_RADIUS_KM = "20"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8787
```

Open:
- Health: http://127.0.0.1:8787/health
- API docs: http://127.0.0.1:8787/docs

The SQLite database is created automatically in `data/tomdom.sqlite3`.

## API
- `GET /api/v1/leads` list and filter leads
- `POST /api/v1/leads` add a lead
- `GET /api/v1/leads/{id}` read a lead
- `PATCH /api/v1/leads/{id}` update a lead
- `GET /api/v1/leads-export.csv` export leads

Every lead must include its source URL, source name, location and measured distance from Bartoszyce. The API rejects distances above 20 km and duplicate source URLs.

## Current limitations
This is an initial local MVP, not yet a production server:
- no login or user roles yet;
- no automatic source crawlers/geocoding yet;
- no Android/PWA frontend yet;
- no remote access; bind to 127.0.0.1 only;
- no automated backup scheduler yet.

Do not expose this service to the public internet. Add authentication, TLS, backups and a security review before LAN-wide or remote deployment.
