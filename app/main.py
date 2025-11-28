from fastapi import FastAPI
from .database import create_tables
from .api.endpoints import router

# Create database tables
create_tables()

app = FastAPI(
    title="SMART Predictive Calendar API",
    description="AI-powered recurring transaction prediction system",
    version="1.0.0"
)

# Include routers
app.include_router(router, prefix="/api/v1", tags=["predictions"])

@app.get("/")
async def root():
    return {
        "message": "SMART Predictive Calendar API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}