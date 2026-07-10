# Software Requirements Specification (SRS)
## Project Name: Enterprise AI Workforce Intelligence Platform

---

## 1. Introduction
This document defines the requirements specification for the **Enterprise AI Workforce Intelligence Platform**, a real-time, AI-driven workforce allocation platform built for TalentSphere AI. It targets optimizing billable resource utilization, predicting future bench overhead, and automating the matching of engineers to client project pipelines.

---

## 2. Functional Requirements

### 2.1 User Roles & Personas
- **Employee (Engineer):** Can authenticate, manage profile text (skills inventory, certifications, overall years of experience), and view assigned projects and learning recommendations. Can upload PDF/docx resumes to auto-extract skills.
- **Manager (Project Manager):** Can register projects, set technical requirements (target skills, experience minimums, and matching weights), view matching recommendations, and audit active team lists.
- **Resource Manager:** Holds authority over project assignments. Can approve allocations, view the bench list, and query predictive utilization capacity.
- **HR / Learning & Development:** Manages training courses, matches skill gaps to internal learning modules, and reviews skill heatmaps.
- **Admin:** Manages system credentials, departments creation, and audits system-wide audit logs.

### 2.2 Core Modules
1. **Authentication:** JWT secure login, hashing (bcrypt), token validation, and Role-Based Access Control (RBAC).
2. **Profile & Skill Management:** Resume parser to extract skills and metadata; manual skills inventory update with proficiency (Beginner, Intermediate, Expert, Master) and experience years.
3. **Project Management:** Project registry with timeline period, priorities (Low, Medium, High, Critical), budgets, target team sizes, and detailed skill requirements.
4. **AI Recommendation Engine:** Semantic matching via sentence embeddings, TF-IDF fallback, structured availability calculations, skill-gap analysis, and course recommendation suggestions.
5. **Dashboard Analytics:** High-level utilization charts, bench count logs, department charts, supply/demand heatmaps, and bench forecasts (30/60/90 days).
6. **Reporting Systems:** Pivot grid skills matrix, allocations list, and bench idle aging reports.

---

## 3. System Requirements & Interface
- **Frontend Client:** Single Page Application built on React 19, TypeScript, Tailwind CSS, and Recharts.
- **Backend API Server:** Restful APIs using FastAPI, SQLAlchemy 2.0, and Pydantic validation.
- **Database:** PostgreSQL 15 for persistent structured tables.
- **AI Core:** Sentence Transformers model (`all-MiniLM-L6-v2`) and Scikit-learn machine learning utils.
- **Target OS:** Cross-platform (Windows, Linux, macOS) containerized on Docker.

---

## 4. Non-Functional Requirements
- **Performance:** Recommendation latency under 1.5 seconds locally.
- **Security:** Hashed passwords at rest, HTTPS REST APIs, role-based endpoint guards.
- **Availability:** Decoupled frontend/backend components for 99.9% uptime.
- **Resilience:** Automatic local fallback to TF-IDF matching if Hugging Face connectivity is blocked.
