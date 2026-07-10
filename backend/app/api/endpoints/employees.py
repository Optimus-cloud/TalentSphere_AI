from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models
from app.api.deps import get_current_user, RoleChecker
from app.core import security
from app.schemas.employee import EmployeeResponse, EmployeeCreate, EmployeeUpdate
from app.schemas.skill import EmployeeSkillCreate, EmployeeSkillResponse, SkillResponse
from app.schemas.certification import CertificationCreate, CertificationResponse

router = APIRouter()

# Permissions
admin_or_hr = RoleChecker(["Admin", "HR"])
admin_hr_or_manager = RoleChecker(["Admin", "HR", "Manager"])

@router.get("/", response_model=List[EmployeeResponse])
def read_employees(
    db: Session = Depends(get_db),
    department_id: Optional[int] = None,
    availability_status: Optional[str] = None,
    role: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: models.Employee = Depends(get_current_user)
):
    """
    List all employees. Optionally filter by department, availability, or role.
    """
    query = db.query(models.Employee)
    if department_id is not None:
        query = query.filter(models.Employee.department_id == department_id)
    if availability_status is not None:
        query = query.filter(models.Employee.availability_status == availability_status)
    if role is not None:
        query = query.filter(models.Employee.role == role)
        
    return query.offset(skip).limit(limit).all()

@router.get("/skills/catalog", response_model=List[SkillResponse])
def get_skills_catalog(
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Get all organization technical skills registered in the catalog database.
    """
    return db.query(models.Skill).order_by(models.Skill.name).all()

@router.post("/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(
    employee_in: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_or_hr)
):
    """
    Create a new employee. Restricted to Admin and HR.
    """
    existing_user = db.query(models.Employee).filter(models.Employee.email == employee_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An employee with this email already exists."
        )
        
    # Hash password
    hashed_password = security.get_password_hash(employee_in.password)
    
    db_obj = models.Employee(
        email=employee_in.email,
        password_hash=hashed_password,
        first_name=employee_in.first_name,
        last_name=employee_in.last_name,
        role=employee_in.role,
        experience_years=employee_in.experience_years,
        availability_status=employee_in.availability_status,
        bench_date=employee_in.bench_date,
        department_id=employee_in.department_id,
        manager_id=employee_in.manager_id
    )
    
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    
    # If the role is Manager, automatically create a manager profile
    if db_obj.role == "Manager":
        manager_profile = models.Manager(employee_id=db_obj.id, department_id=db_obj.department_id)
        db.add(manager_profile)
        db.commit()
        
    return db_obj

@router.get("/{id}", response_model=EmployeeResponse)
def read_employee_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Get detailed information for a specific employee.
    """
    employee = db.query(models.Employee).filter(models.Employee.id == id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    return employee

@router.put("/{id}", response_model=EmployeeResponse)
def update_employee(
    id: int,
    employee_in: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Update employee information. 
    Restricted to Admin/HR, or the employee modifying their own details.
    """
    employee = db.query(models.Employee).filter(models.Employee.id == id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
        
    # Check permissions
    if current_user.role not in ["Admin", "HR"] and current_user.id != id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update this employee's details."
        )
        
    # Update fields
    update_data = employee_in.model_dump(exclude_unset=True)
    
    if "password" in update_data and update_data["password"]:
        password_hash = security.get_password_hash(update_data["password"])
        employee.password_hash = password_hash
        del update_data["password"]
        
    # For roles, restrict changing of roles to Admin/HR
    if "role" in update_data and current_user.role not in ["Admin", "HR"]:
        del update_data["role"]
        
    for field, value in update_data.items():
        setattr(employee, field, value)
        
    db.commit()
    db.refresh(employee)
    
    # Handle manager profile update if role changed to/from Manager
    if employee.role == "Manager":
        exists = db.query(models.Manager).filter(models.Manager.employee_id == employee.id).first()
        if not exists:
            mgr_prof = models.Manager(employee_id=employee.id, department_id=employee.department_id)
            db.add(mgr_prof)
            db.commit()
            
    return employee

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_or_hr)
):
    """
    Delete an employee. Restricted to Admin and HR.
    """
    employee = db.query(models.Employee).filter(models.Employee.id == id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    db.delete(employee)
    db.commit()
    return None

@router.post("/{id}/skills", response_model=EmployeeSkillResponse)
def add_or_update_employee_skill(
    id: int,
    skill_in: EmployeeSkillCreate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Add or update a skill on an employee profile.
    Restricted to Admin, HR, Managers, or the employee modifying their own skills.
    """
    # Check permissions
    if current_user.role not in ["Admin", "HR", "Manager"] and current_user.id != id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update this profile's skills."
        )
        
    # Verify skill exists
    skill = db.query(models.Skill).filter(models.Skill.id == skill_in.skill_id).first()
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill reference not found."
        )
        
    emp_skill = db.query(models.EmployeeSkill).filter(
        models.EmployeeSkill.employee_id == id,
        models.EmployeeSkill.skill_id == skill_in.skill_id
    ).first()
    
    if emp_skill:
        # Update
        emp_skill.proficiency_level = skill_in.proficiency_level
        emp_skill.experience_years = skill_in.experience_years
    else:
        # Create
        emp_skill = models.EmployeeSkill(
            employee_id=id,
            skill_id=skill_in.skill_id,
            proficiency_level=skill_in.proficiency_level,
            experience_years=skill_in.experience_years
        )
        db.add(emp_skill)
        
    db.commit()
    db.refresh(emp_skill)
    return emp_skill

@router.post("/{id}/certifications", response_model=CertificationResponse)
def add_employee_certification(
    id: int,
    cert_in: CertificationCreate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Add a certification to an employee profile.
    Restricted to Admin, HR, or the employee themselves.
    """
    if current_user.role not in ["Admin", "HR"] and current_user.id != id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to add certifications to this profile."
        )
        
    db_obj = models.Certification(
        employee_id=id,
        name=cert_in.name,
        issuing_organization=cert_in.issuing_organization,
        issue_date=cert_in.issue_date,
        expiry_date=cert_in.expiry_date,
        credential_id=cert_in.credential_id
    )
    
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj
