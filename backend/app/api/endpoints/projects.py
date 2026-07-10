from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import datetime

from app.db.session import get_db
from app.db import models
from app.api.deps import get_current_user, RoleChecker
from app.schemas.project import ProjectResponse, ProjectCreate, ProjectUpdate, ProjectRequirementCreate, ProjectRequirementResponse
from app.schemas.assignment import ProjectAssignmentResponse, ProjectAssignmentCreate

router = APIRouter()

admin_mgr_or_rm = RoleChecker(["Admin", "Manager", "Resource Manager"])
admin_or_rm = RoleChecker(["Admin", "Resource Manager"])

@router.get("/", response_model=List[ProjectResponse])
def read_projects(
    db: Session = Depends(get_db),
    status: Optional[str] = None,
    priority: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: models.Employee = Depends(get_current_user)
):
    """
    List projects with optional filtering by status or priority.
    """
    query = db.query(models.Project)
    if status is not None:
        query = query.filter(models.Project.status == status)
    if priority is not None:
        query = query.filter(models.Project.priority == priority)
    return query.offset(skip).limit(limit).all()

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project_in: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_or_rm)
):
    """
    Create a new project along with its technical requirements.
    Restricted to Admin, Manager, and Resource Manager.
    """
    # Verify manager profile exists if manager_id is provided
    if project_in.manager_id:
        mgr = db.query(models.Manager).filter(models.Manager.id == project_in.manager_id).first()
        if not mgr:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Manager profile with ID {project_in.manager_id} not found."
            )
            
    db_obj = models.Project(
        name=project_in.name,
        client_name=project_in.client_name,
        budget=project_in.budget,
        start_date=project_in.start_date,
        end_date=project_in.end_date,
        priority=project_in.priority,
        status=project_in.status,
        team_size_target=project_in.team_size_target,
        description=project_in.description,
        manager_id=project_in.manager_id
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    
    # Process requirements if any
    if project_in.requirements:
        for req in project_in.requirements:
            skill = db.query(models.Skill).filter(models.Skill.id == req.skill_id).first()
            if not skill:
                continue
            db_req = models.ProjectRequirement(
                project_id=db_obj.id,
                skill_id=req.skill_id,
                min_proficiency=req.min_proficiency,
                min_experience_years=req.min_experience_years,
                weight=req.weight
            )
            db.add(db_req)
        db.commit()
        db.refresh(db_obj)
        
    return db_obj

@router.get("/{id}", response_model=ProjectResponse)
def read_project_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Get details for a specific project.
    """
    proj = db.query(models.Project).filter(models.Project.id == id).first()
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    return proj

@router.put("/{id}", response_model=ProjectResponse)
def update_project(
    id: int,
    proj_in: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_or_rm)
):
    """
    Update project details. Restricted to Admin, Manager, and Resource Manager.
    """
    proj = db.query(models.Project).filter(models.Project.id == id).first()
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
        
    if proj_in.manager_id:
        mgr = db.query(models.Manager).filter(models.Manager.id == proj_in.manager_id).first()
        if not mgr:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Manager profile with ID {proj_in.manager_id} not found."
            )
            
    update_data = proj_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(proj, field, value)
        
    db.commit()
    db.refresh(proj)
    return proj

@router.post("/{id}/requirements", response_model=ProjectRequirementResponse)
def add_project_requirement(
    id: int,
    req_in: ProjectRequirementCreate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_or_rm)
):
    """
    Add a technical skill requirement to a project.
    """
    proj = db.query(models.Project).filter(models.Project.id == id).first()
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
        
    skill = db.query(models.Skill).filter(models.Skill.id == req_in.skill_id).first()
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found"
        )
        
    # Check if requirement already exists
    db_req = db.query(models.ProjectRequirement).filter(
        models.ProjectRequirement.project_id == id,
        models.ProjectRequirement.skill_id == req_in.skill_id
    ).first()
    
    if db_req:
        db_req.min_proficiency = req_in.min_proficiency
        db_req.min_experience_years = req_in.min_experience_years
        db_req.weight = req_in.weight
    else:
        db_req = models.ProjectRequirement(
            project_id=id,
            skill_id=req_in.skill_id,
            min_proficiency=req_in.min_proficiency,
            min_experience_years=req_in.min_experience_years,
            weight=req_in.weight
        )
        db.add(db_req)
        
    db.commit()
    db.refresh(db_req)
    return db_req

@router.post("/{id}/assignments", response_model=ProjectAssignmentResponse)
def assign_employee_to_project(
    id: int,
    assignment_in: ProjectAssignmentCreate,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_or_rm)
):
    """
    Assign an employee to a project. 
    Restricted to Admin and Resource Manager.
    Automatically recalculates employee availability status and triggers notifications.
    """
    proj = db.query(models.Project).filter(models.Project.id == id).first()
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
        
    emp = db.query(models.Employee).filter(models.Employee.id == assignment_in.employee_id).first()
    if not emp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
        
    # Verify assignment payload matches URL project ID
    if assignment_in.project_id != id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assignment project_id must match the resource path project ID."
        )
        
    # Create the project assignment
    db_assign = models.ProjectAssignment(
        project_id=id,
        employee_id=assignment_in.employee_id,
        assigned_role=assignment_in.assigned_role,
        start_date=assignment_in.start_date,
        end_date=assignment_in.end_date,
        allocation_percentage=assignment_in.allocation_percentage,
        status=assignment_in.status
    )
    db.add(db_assign)
    db.commit()
    db.refresh(db_assign)
    
    # Calculate employee's total active allocations
    # Active meaning assignment status is "Approved" and dates encompass today
    today = datetime.date.today()
    active_assignments = db.query(models.ProjectAssignment).filter(
        models.ProjectAssignment.employee_id == emp.id,
        models.ProjectAssignment.status == "Approved",
        models.ProjectAssignment.start_date <= today,
        models.ProjectAssignment.end_date >= today
    ).all()
    
    total_allocation = sum([a.allocation_percentage for a in active_assignments])
    
    # Update employee availability status
    if total_allocation >= 100:
        emp.availability_status = "Fully Allocated"
    elif total_allocation > 0:
        emp.availability_status = "Partially Allocated"
    else:
        emp.availability_status = "Available"
        
    db.commit()
    
    # Trigger dynamic notification to employee
    notif = models.Notification(
        user_id=emp.id,
        title="New Project Assignment",
        message=f"You have been assigned as a {db_assign.assigned_role} on the project '{proj.name}' at {db_assign.allocation_percentage}% allocation.",
        type="allocation"
    )
    db.add(notif)
    db.commit()
    
    return db_assign
