from typing import Optional
from pydantic import BaseModel, Field

class SkillBase(BaseModel):
    name: str = Field(..., max_length=100, examples=["Python"])
    category: str = Field(..., max_length=50, examples=["Backend"])
    description: Optional[str] = Field(None, examples=["Core programming language for backend."])

class SkillCreate(SkillBase):
    pass

class SkillResponse(SkillBase):
    id: int

    class Config:
        from_attributes = True

class EmployeeSkillBase(BaseModel):
    proficiency_level: str = Field(..., examples=["Expert"])  # Beginner, Intermediate, Expert, Master
    experience_years: float = Field(default=0.0, ge=0.0, examples=[3.5])

class EmployeeSkillCreate(EmployeeSkillBase):
    skill_id: int

class EmployeeSkillResponse(EmployeeSkillBase):
    skill_id: int
    skill: SkillResponse

    class Config:
        from_attributes = True
