from typing import Optional
from pydantic import BaseModel, Field
import datetime
from app.schemas.employee import EmployeeSimpleResponse

# Simple project response to avoid circular dependency
class ProjectSimpleResponse(BaseModel):
    id: int
    name: str
    client_name: str
    status: str

    class Config:
        from_attributes = True

class ProjectAssignmentBase(BaseModel):
    project_id: int
    employee_id: int
    assigned_role: str = Field(..., max_length=50, examples=["Lead AI Engineer"])
    start_date: datetime.date
    end_date: datetime.date
    allocation_percentage: int = Field(default=100, ge=1, le=100, examples=[100])
    status: str = Field(default="Requested", examples=["Requested"])  # Requested, Approved, Released

class ProjectAssignmentCreate(ProjectAssignmentBase):
    pass

class ProjectAssignmentUpdate(BaseModel):
    assigned_role: Optional[str] = None
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    allocation_percentage: Optional[int] = None
    status: Optional[str] = None

class ProjectAssignmentResponse(ProjectAssignmentBase):
    id: int
    employee: EmployeeSimpleResponse
    project: ProjectSimpleResponse

    class Config:
        from_attributes = True
