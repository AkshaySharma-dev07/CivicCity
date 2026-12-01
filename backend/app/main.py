
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.analysis import router as analysis_router
from backend.app.api.admin import router as admin_router
from backend.app.api.root_cause import router as root_cause_router
from backend.app.database import initialize_database
from backend.app.api.complaints import router as complaints_router
from backend.app.api.recurrence import router as recurrence_router
from backend.app.api.incidents import router as incidents_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="CivicCity API",
    description="AI-powered civic grievance intelligence platform",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(complaints_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")
app.include_router(root_cause_router, prefix="/api")
app.include_router(recurrence_router, prefix="/api")
app.include_router(incidents_router, prefix="/api")
app.include_router(admin_router, prefix="/api")


@app.get("/")
def root():
    return {
        "message": "Welcome to CivicCity",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "initialized"
    }
