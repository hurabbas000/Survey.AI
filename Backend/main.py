from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import openai
from typing import List, Optional

from models import User, Survey, Response, AIInsight, TokenData
from database import get_database, init_db
from auth import create_access_token, verify_token, get_password_hash, verify_password
from routers import auth, surveys, responses, ai, oauth, advanced_surveys, reports, websocket, analytics

# Initialize OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database connection
    await init_db()
    yield
    # Cleanup
    pass

app = FastAPI(
    title="Survey Platform API",
    description="AI-powered survey platform with MongoDB backend",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(oauth.router, prefix="/oauth", tags=["oauth"])
app.include_router(surveys.router, prefix="/surveys", tags=["surveys"])
app.include_router(advanced_surveys.router, prefix="/surveys", tags=["advanced_surveys"])
app.include_router(responses.router, prefix="/responses", tags=["responses"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(websocket.router, prefix="/ws", tags=["websocket"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])

@app.get("/")
async def root():
    return {"message": "Survey Platform API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    try:
        # Check database connection
        db = get_database()
        await db.command("ping")
        return {"status": "healthy", "database": "connected"}
    except ConnectionFailure:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
