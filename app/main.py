from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .database import connect_to_mongo, close_mongo_connection, get_database
from .routers import sales, seeder

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()

app = FastAPI(
    title="Sales Microservice",
    description="A microservice for managing sales data with calculations",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(sales.router)
app.include_router(seeder.router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Sales Microservice API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "seeder": "/seeder",
            "sales": "/sales"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        db = get_database()
        # Simple connectivity check
        await db.command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database connection failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    print("Starting server...")
    print("Server started at http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)