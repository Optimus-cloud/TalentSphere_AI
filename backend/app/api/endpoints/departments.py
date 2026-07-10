from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models
from app.api.deps import get_current_user, RoleChecker
from app.schemas.department import DepartmentResponse, DepartmentCreate

router = APIRouter()

admin_only = RoleChecker(["Admin"])

@router.get("/", response_model=List[DepartmentResponse])
def read_departments(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    List all departments in the organization.
    """
    return db.query(models.Department).all()

@router.post("/", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
def create_department(
    dept_in: DepartmentCreate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_only)
):
    """
    Create a new department. Restricted to Admin.
    """
    existing_dept = db.query(models.Department).filter(
        (models.Department.code == dept_in.code) | 
        (models.Department.name == dept_in.name)
    ).first()
    
    if existing_dept:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Department with this name or code already exists."
        )
        
    db_obj = models.Department(
        name=dept_in.name,
        code=dept_in.code,
        cost_center=dept_in.cost_center
    )
    
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj
