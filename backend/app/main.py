from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.api import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend services for the Enterprise AI Workforce Intelligence Platform.",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc"
)

# Set up CORS (Cross-Origin Resource Sharing)
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include core API routes
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    """
    Health check and platform info endpoint.
    """
    return {
        "name": settings.PROJECT_NAME,
        "status": "running",
        "api_docs_url": f"{settings.API_V1_STR}/docs",
        "version": "1.0.0"
    }
