import io
import re
from typing import List, Dict, Any, Optional
import pdfplumber
import docx
from sqlalchemy.orm import Session
from app.db import models

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract clean text content from a PDF file using pdfplumber.
    """
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error parsing PDF: {e}")
    return text

def extract_text_from_docx(file_bytes: bytes) -> str:
    """
    Extract text content from a Word (.docx) file using python-docx.
    """
    text = ""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        for paragraph in doc.paragraphs:
            if paragraph.text:
                text += paragraph.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"
    except Exception as e:
        print(f"Error parsing DOCX: {e}")
    return text

def parse_resume(file_bytes: bytes, filename: str, db: Session) -> Dict[str, Any]:
    """
    Parse a resume, extract text, scan for contact details, estimate experience, 
    and identify matches against the DB skills inventory.
    """
    ext = filename.split(".")[-1].lower()
    if ext == "pdf":
        text = extract_text_from_pdf(file_bytes)
    elif ext in ["docx", "doc"]:
        text = extract_text_from_docx(file_bytes)
    else:
        text = file_bytes.decode("utf-8", errors="ignore")

    # 1. Extract Email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    email = email_match.group(0) if email_match else None

    # 2. Extract Phone
    phone_match = re.search(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
    phone = phone_match.group(0) if phone_match else None

    # 3. Estimate Years of Experience
    # Looks for phrases like "5 years of experience", "7+ years", "3.5 yrs"
    exp_patterns = [
        r'(\d+(?:\.\d+)?)\s*(?:\+)?\s*yrs?(?:\s+of)?\s*experience',
        r'experience\s*:\s*(\d+(?:\.\d+)?)\s*years?',
        r'(\d+(?:\.\d+)?)\s*\+?\s*years?\s+in\s+software',
        r'(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+experience'
    ]
    
    exp_years = 0.0
    for pattern in exp_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                exp_years = float(match.group(1))
                break
            except ValueError:
                continue

    # 4. Extract Skills present in our DB
    # Fetch all skills names from database
    db_skills = db.query(models.Skill).all()
    matched_skills = []
    
    # Preprocess text for matching
    clean_text = text.lower()
    
    for skill in db_skills:
        skill_name_lower = skill.name.lower()
        
        # Word boundary search to avoid matching substrings (e.g. "Go" in "Django")
        # We handle multi-word skills like "Sentence Transformers" or "Project Management"
        # and special characters like HTML/CSS or Node.js
        escaped_skill = re.escape(skill_name_lower)
        
        # Adjust boundaries for skills that end with special characters like C++ or .NET
        pattern = rf'\b{escaped_skill}\b'
        if skill_name_lower.endswith('+') or skill_name_lower.endswith('#') or '.' in skill_name_lower:
            pattern = rf'(?:^|[\s,;:]){escaped_skill}(?:$|[\s,;:?])'
            
        if re.search(pattern, clean_text):
            matched_skills.append({
                "id": skill.id,
                "name": skill.name,
                "category": skill.category
            })

    return {
        "email": email,
        "phone": phone,
        "experience_years": exp_years if exp_years > 0.0 else 1.0,  # Default to 1.0 if not found
        "matched_skills": matched_skills,
        "raw_text_length": len(text)
    }
