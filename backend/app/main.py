
from contextlib import asynccontextmanager
from backend.app.analysis import router as analysis_router
from fastapi import FastAPI
from backend.app.api.root_cause import router as root_cause_router
from backend.app.database import initialize_database
from backend.app.api.complaints import router as complaints_router
from backend.app.api.recurrence import router as recurrence_router
from backend.app.api.incidents import router as incidents_router
@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


# 1. Create the FastAPI application first
app = FastAPI(
    title="CivicCity API",
    description="AI-powered civic grievance intelligence platform",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(complaints_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")
app.include_router(root_cause_router, prefix="/api")
app.include_router(recurrence_router, prefix="/api")
app.include_router(incidents_router, prefix="/api")

# 2. Register API routers after creating the application
app.include_router(complaints_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")

# 3. Define general endpoints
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
