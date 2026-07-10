from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional

from app.db.session import get_db
from app.db import models
from app.api.deps import get_current_user, RoleChecker
from app.services.parser import parse_resume
from app.services.matching import match_employees_to_project, calculate_similarity_score, build_employee_profile_text

router = APIRouter()

# Permissions
admin_mgr_or_rm = RoleChecker(["Admin", "Manager", "Resource Manager"])

@router.get("/recommend", response_model=List[Dict[str, Any]])
def recommend_candidates(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(admin_mgr_or_rm)
):
    """
    Get ranked candidate recommendations for a project using the AI Matching Engine.
    Restricted to Admins, Managers, and Resource Managers.
    """
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
        
    return match_employees_to_project(project_id, db)

@router.post("/parse-resume", response_model=Dict[str, Any])
async def upload_and_parse_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Upload an employee resume (PDF, DOCX) and parse its contents for contact 
    details, years of experience, and skills matching the database.
    """
    # Verify file extension
    ext = file.filename.split(".")[-1].lower()
    if ext not in ["pdf", "docx", "doc", "txt"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload PDF, DOCX, DOC, or TXT."
        )
        
    try:
        contents = await file.read()
        parsed_data = parse_resume(contents, file.filename, db)
        return parsed_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error parsing resume: {str(e)}"
        )

@router.get("/search", response_model=List[Dict[str, Any]])
def semantic_natural_language_search(
    q: str = Query(..., description="Semantic search query, e.g. 'Python developers with AWS experience'"),
    db: Session = Depends(get_db),
    current_user: models.Employee = Depends(get_current_user)
):
    """
    Bonus Feature: Natural Language Semantic Search.
    Queries all employees against a natural language phrase using AI embeddings.
    """
    employees = db.query(models.Employee).filter(models.Employee.role == "Employee").all()
    results = []
    
    # Simple query parsing for structured boosting
    # If query mentions a specific skill or availability requirement, we boost/filter accordingly
    q_lower = q.lower()
    
    # Detect availability requests like "available" or "bench"
    filter_available = "available" in q_lower or "bench" in q_lower or "within 30 days" in q_lower
    
    for emp in employees:
        # Pre-filter by availability if explicitly requested in natural language
        if filter_available and emp.availability_status != "Available":
            continue
            
        emp_text = build_employee_profile_text(emp)
        
        # Calculate cosine similarity of employee description to the NL query
        similarity = calculate_similarity_score(emp_text, q)
        
        # Extract skills matched in the text
        matched_skills = []
        for es in emp.skills:
            if es.skill.name.lower() in q_lower:
                matched_skills.append(es.skill.name)
                
        # Structured keyword boost if exact skills mentioned in the search query are present
        boost = 0.0
        if matched_skills:
            # Add up to 0.15 boost for explicit skills matching
            boost = min(len(matched_skills) * 0.05, 0.15)
            
        final_score = min((similarity + boost) * 100.0, 100.0)
        
        # Compile employee response details
        results.append({
            "employee_id": emp.id,
            "first_name": emp.first_name,
            "last_name": emp.last_name,
            "email": emp.email,
            "role": emp.role,
            "experience_years": emp.experience_years,
            "availability_status": emp.availability_status,
            "search_score": round(final_score, 1),
            "matched_skills_in_query": matched_skills,
            "skills": [es.skill.name for es in emp.skills]
        })
        
    # Sort by search similarity score descending
    results.sort(key=lambda x: x["search_score"], reverse=True)
    
    # Return top 15 results
    return results[:15]
