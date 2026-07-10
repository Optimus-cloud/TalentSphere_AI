from fastapi import APIRouter
from app.api.endpoints import auth, employees, projects, departments, matching, dashboard, reports, notifications

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(employees.router, prefix="/employees", tags=["Employees"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(departments.router, prefix="/departments", tags=["Departments"])
api_router.include_router(matching.router, prefix="/matching", tags=["AI Matching & Search"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard Aggregations"])
api_router.include_router(reports.router, prefix="/reports", tags=["Analytical Reports"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Inbox Notifications"])
