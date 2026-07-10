from typing import Optional
from pydantic import BaseModel, Field

class DepartmentBase(BaseModel):
    name: str = Field(..., max_length=100, examples=["Software Engineering"])
    code: str = Field(..., max_length=10, examples=["ENG"])
    cost_center: str = Field(..., max_length=20, examples=["CC-101"])

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    cost_center: Optional[str] = None

class DepartmentResponse(DepartmentBase):
    id: int

    class Config:
        from_attributes = True
