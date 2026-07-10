from typing import Optional, List
from pydantic import BaseModel, Field
import datetime
from app.schemas.skill import SkillResponse
from app.schemas.employee import EmployeeSimpleResponse

class ProjectRequirementBase(BaseModel):
    skill_id: int
    min_proficiency: str = Field(..., examples=["Intermediate"])
    min_experience_years: float = Field(default=0.0, ge=0.0, examples=[2.0])
    weight: float = Field(default=1.0, ge=0.5, le=5.0, examples=[1.0])

class ProjectRequirementCreate(ProjectRequirementBase):
    pass

class ProjectRequirementResponse(ProjectRequirementBase):
    id: int
    project_id: int
    skill: SkillResponse

    class Config:
        from_attributes = True

class ProjectBase(BaseModel):
    name: str = Field(..., max_length=100, examples=["AI Customer Assistant"])
    client_name: str = Field(..., max_length=100, examples=["UST Internal Innovation"])
    budget: float = Field(default=0.0, ge=0.0)
    start_date: datetime.date
    end_date: datetime.date
    priority: str = Field(default="Medium", examples=["Medium"])  # Low, Medium, High, Critical
    status: str = Field(default="Proposed", examples=["Proposed"])  # Proposed, Active, Completed, On Hold
    team_size_target: int = Field(default=1, ge=1)
    description: Optional[str] = None
    manager_id: Optional[int] = None  # FK to Managers table

class ProjectCreate(ProjectBase):
    requirements: Optional[List[ProjectRequirementCreate]] = []

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    client_name: Optional[str] = None
    budget: Optional[float] = None
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    team_size_target: Optional[int] = None
    description: Optional[str] = None
    manager_id: Optional[int] = None

# Custom Manager profile response for mapping
class ManagerProfileResponse(BaseModel):
    id: int
    employee_id: int
    employee: EmployeeSimpleResponse

    class Config:
        from_attributes = True

class ProjectResponse(ProjectBase):
    id: int
    project_manager: Optional[ManagerProfileResponse] = None
    requirements: List[ProjectRequirementResponse] = []
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True
