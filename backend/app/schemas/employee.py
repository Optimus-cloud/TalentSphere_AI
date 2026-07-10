from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
import datetime
from app.schemas.department import DepartmentResponse
from app.schemas.skill import EmployeeSkillResponse
from app.schemas.certification import CertificationResponse

class EmployeeBase(BaseModel):
    email: EmailStr = Field(..., examples=["engineer@ust.com"])
    first_name: str = Field(..., max_length=50, examples=["John"])
    last_name: str = Field(..., max_length=50, examples=["Doe"])
    role: str = Field(default="Employee", examples=["Employee"])  # Employee, Manager, Resource Manager, HR, Admin
    experience_years: float = Field(default=0.0, ge=0.0, examples=[5.0])
    availability_status: str = Field(default="Available", examples=["Available"])  # Available, Partially Allocated, Fully Allocated, On Leave
    bench_date: Optional[datetime.date] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None

class EmployeeCreate(EmployeeBase):
    password: str = Field(..., min_length=6, examples=["Password@123"])

class EmployeeUpdate(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: Optional[str] = None
    experience_years: Optional[float] = None
    availability_status: Optional[str] = None
    bench_date: Optional[datetime.date] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    password: Optional[str] = None

class EmployeeSimpleResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    role: str

    class Config:
        from_attributes = True

class EmployeeResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    role: str
    experience_years: float
    availability_status: str
    bench_date: Optional[datetime.date] = None
    resume_url: Optional[str] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    
    # Nested relationships
    department: Optional[DepartmentResponse] = None
    manager: Optional[EmployeeSimpleResponse] = None
    skills: List[EmployeeSkillResponse] = []
    certifications: List[CertificationResponse] = []

    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True
