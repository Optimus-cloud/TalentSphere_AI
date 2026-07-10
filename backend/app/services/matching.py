import numpy as np
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Tuple
import datetime

# Attempt to import Sentence Transformers, fallback to TF-IDF if offline/unavailable
try:
    from sentence_transformers import SentenceTransformer
    # Load MiniLM model globally (approx. 120MB)
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    HAS_TRANSFORMERS = True
    print("AI Matching Engine: Loaded SentenceTransformers 'all-MiniLM-L6-v2' successfully.")
except Exception as e:
    print(f"AI Matching Engine WARNING: SentenceTransformers not loaded ({e}). Falling back to TF-IDF.")
    HAS_TRANSFORMERS = False
    embedding_model = None

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.db import models

def build_employee_profile_text(employee: models.Employee) -> str:
    """
    Construct a dense textual representation of an employee's professional profile.
    """
    skills_list = []
    for es in employee.skills:
        skills_list.append(f"{es.skill.name} (level: {es.proficiency_level}, experience: {es.experience_years} years)")
    skills_str = ", ".join(skills_list)
    
    certs_list = [c.name for c in employee.certifications]
    certs_str = ", ".join(certs_list)
    
    profile_text = (
        f"Employee role is {employee.role}. "
        f"They have {employee.experience_years} total years of experience. "
        f"Possessed skills: {skills_str or 'None'}. "
        f"Active certifications: {certs_str or 'None'}."
    )
    return profile_text

def build_project_requirement_text(project: models.Project) -> str:
    """
    Construct a dense textual representation of a project's technical requirement profiles.
    """
    reqs_list = []
    for req in project.requirements:
        reqs_list.append(f"{req.skill.name} (minimum proficiency: {req.min_proficiency}, minimum experience: {req.min_experience_years} years)")
    reqs_str = ", ".join(reqs_list)
    
    proj_text = (
        f"Project name: {project.name}. "
        f"Description: {project.description or ''}. "
        f"Priority: {project.priority}. "
        f"Required technical skills: {reqs_str or 'None'}."
    )
    return proj_text

def calculate_similarity_score(text_a: str, text_b: str) -> float:
    """
    Calculate similarity between two text profiles using SentenceTransformers or TF-IDF.
    """
    if HAS_TRANSFORMERS and embedding_model is not None:
        try:
            emb_a = embedding_model.encode(text_a, convert_to_numpy=True)
            emb_b = embedding_model.encode(text_b, convert_to_numpy=True)
            
            # Cosine similarity
            dot_prod = np.dot(emb_a, emb_b)
            norm_a = np.linalg.norm(emb_a)
            norm_b = np.linalg.norm(emb_b)
            
            if norm_a == 0 or norm_b == 0:
                return 0.0
            return float(dot_prod / (norm_a * norm_b))
        except Exception as e:
            print(f"Transformers embedding failed ({e}), falling back to TF-IDF.")
            
    # TF-IDF Cosine Similarity Fallback (100% Offline & Reliable)
    try:
        vectorizer = TfidfVectorizer()
        tfidf = vectorizer.fit_transform([text_a, text_b])
        sim = cosine_similarity(tfidf[0:1], tfidf[1:2])
        return float(sim[0][0])
    except Exception as e:
        print(f"TF-IDF similarity failed ({e}). Returning 0.0.")
        return 0.0

def match_employees_to_project(
    project_id: int, 
    db: Session, 
    min_match_threshold: float = 0.2
) -> List[Dict[str, Any]]:
    """
    Ranks all employees against a project's requirements using AI and structured rules.
    Outputs: Match Score, Reason, Missing Skills, and Learning Recommendations.
    """
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        return []
        
    project_text = build_project_requirement_text(project)
    
    # Extract project skill requirements mapping for structured checks
    # Key: skill_id, Value: (min_proficiency_str, min_experience_years_float, weight_float)
    proj_reqs = {}
    for req in project.requirements:
        proj_reqs[req.skill_id] = {
            "name": req.skill.name,
            "min_proficiency": req.min_proficiency,
            "min_exp": req.min_experience_years,
            "weight": req.weight
        }
        
    employees = db.query(models.Employee).filter(models.Employee.role == "Employee").all()
    results = []
    
    proficiency_weights = {
        "Beginner": 1,
        "Intermediate": 2,
        "Expert": 3,
        "Master": 4
    }
    
    for emp in employees:
        emp_text = build_employee_profile_text(emp)
        
        # 1. Semantic Similarity Score (40% weight)
        semantic_sim = calculate_similarity_score(emp_text, project_text)
        
        # 2. Structured Skills Matching Score (40% weight)
        emp_skills = {es.skill_id: es for es in emp.skills}
        
        total_req_weight = sum([r["weight"] for r in proj_reqs.values()]) or 1.0
        weighted_skills_match = 0.0
        missing_skills = []
        gaps_detected = []
        
        for skill_id, req in proj_reqs.items():
            skill_name = req["name"]
            
            if skill_id not in emp_skills:
                missing_skills.append(skill_name)
                # Suggest course for missing skill
                continue
                
            es = emp_skills[skill_id]
            
            # Check experience gap
            exp_met = es.experience_years >= req["min_exp"]
            
            # Check proficiency gap
            emp_level = proficiency_weights.get(es.proficiency_level, 0)
            req_level = proficiency_weights.get(req["min_proficiency"], 0)
            prof_met = emp_level >= req_level
            
            skill_score = 0.5  # Base score for having the skill
            if exp_met:
                skill_score += 0.25
            if prof_met:
                skill_score += 0.25
                
            # Add to weighted match
            weighted_skills_match += (skill_score * req["weight"])
            
            if not exp_met or not prof_met:
                gaps_detected.append({
                    "skill": skill_name,
                    "reason": f"Required {req['min_proficiency']} ({req['min_exp']}y exp), candidate has {es.proficiency_level} ({es.experience_years}y exp)"
                })
                
        skills_score = weighted_skills_match / total_req_weight
        
        # 3. Experience and Certifications Score (10% weight)
        # Check overall years of experience relative to project manager requirements or scale
        # If employee has overall experience >= 5 years, give full experience mark
        exp_score = min(emp.experience_years / 8.0, 1.0)
        
        # 4. Availability Score (10% weight)
        availability_score = 1.0
        if emp.availability_status == "Fully Allocated":
            availability_score = 0.1
        elif emp.availability_status == "Partially Allocated":
            availability_score = 0.6
        elif emp.availability_status == "On Leave":
            availability_score = 0.0
            
        # Combine into final Match Score (0 - 100%)
        # Scale: Semantic (40%) + Skills (40%) + Overall Experience (10%) + Availability (10%)
        final_score = (
            (semantic_sim * 0.40) + 
            (skills_score * 0.40) + 
            (exp_score * 0.10) + 
            (availability_score * 0.10)
        ) * 100.0
        
        # Limit score range
        final_score = max(min(final_score, 100.0), 0.0)
        
        # Generate dynamic descriptive reasons
        reasons = []
        if semantic_sim > 0.6:
            reasons.append("Strong semantic correlation with the project description.")
        if skills_score > 0.7:
            reasons.append("Matches the majority of required skillsets.")
        elif skills_score > 0.4:
            reasons.append("Possesses core required skills.")
        else:
            reasons.append("Has low correlation with required skill sets.")
            
        if emp.experience_years >= 5:
            reasons.append(f"Highly experienced professional ({emp.experience_years} years).")
            
        if emp.availability_status == "Available":
            reasons.append("Currently available for immediate allocation.")
        elif emp.availability_status == "Partially Allocated":
            reasons.append("Partially allocated, available for concurrent support.")
            
        # 5. Fetch recommended courses for missing/gap skills
        # Query course suggestions for missing skills
        recommended_courses = []
        all_gaps = missing_skills + [g["skill"] for g in gaps_detected]
        
        if all_gaps:
            courses = db.query(models.TrainingRecommendation).filter(
                models.TrainingRecommendation.skill_id.in_(
                    db.query(models.Skill.id).filter(models.Skill.name.in_(all_gaps))
                )
            ).all()
            for c in courses:
                recommended_courses.append({
                    "skill": c.skill.name,
                    "course_name": c.course_name,
                    "provider": c.suggested_provider
                })
            
            # If no custom courses mapped in DB, provide default placeholders
            for gap in all_gaps:
                if not any(course["skill"] == gap for course in recommended_courses):
                    recommended_courses.append({
                        "skill": gap,
                        "course_name": f"Mastering {gap} - Core Development Path",
                        "provider": "Udemy (Internal Catalog)"
                    })

        results.append({
            "employee_id": emp.id,
            "first_name": emp.first_name,
            "last_name": emp.last_name,
            "email": emp.email,
            "experience_years": emp.experience_years,
            "availability_status": emp.availability_status,
            "match_score": round(final_score, 1),
            "semantic_score": round(semantic_sim * 100, 1),
            "skills_score": round(skills_score * 100, 1),
            "reasons": reasons,
            "missing_skills": missing_skills,
            "gaps_detected": gaps_detected,
            "recommended_courses": recommended_courses
        })

    # Sort results by match score descending
    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results
