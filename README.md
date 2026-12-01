# CivicCity

**Grievance Root-Cause Intelligence and Repeat-Complaint Prevention**

CivicCity is an AI-assisted civic grievance intelligence platform designed to help identify recurring complaint patterns, investigate possible root causes, and track whether interventions reduce repeat complaints.

## Core capabilities

- Complaint management and status tracking.
- Department-wise complaint analytics.
- Recurring complaint pattern detection.
- Incident creation and complaint association.
- Root-cause hypothesis generation and persistence.
- Repeat-failure tracking and intervention metrics.
- Dashboard for investigation and monitoring.

## Architecture

- Frontend: React and Vite.
- Backend: Python and FastAPI.
- Database: SQLite.
- API communication: HTTP/JSON.

## Run locally

### Backend

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Backend health check: `http://127.0.0.1:8000/health`

API documentation: `http://127.0.0.1:8000/docs`

### Frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite, normally `http://127.0.0.1:5173`.

### Production frontend build

```powershell
cd frontend
npm run build
```

The production output is generated in `frontend/dist`.

## Data and responsible use

The development dataset includes synthetic complaints. Synthetic records are not real citizen reports and must not be represented as such.

Detected complaint clusters indicate patterns for investigation. They are not automatically confirmed incidents. Root-cause outputs are hypotheses and require human verification before operational decisions.

## Current limitations

- Root-cause analysis is an investigative aid, not proof of causation.
- Pattern detection depends on complaint quality and available data.
- Development data and local SQLite storage are not production infrastructure.
- Authentication, deployment hardening, and comprehensive automated testing require further work.

## Challenge

Built for the PromptWars × DevLinkHub challenge:

**Grievance Root-Cause Intelligence and Repeat-Complaint Prevention.**
