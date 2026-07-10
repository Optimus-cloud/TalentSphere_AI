# Enterprise AI Workforce Intelligence Platform

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)](#)
[![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)](#)
[![FastAPI Version](https://img.shields.io/badge/FastAPI-0.111-blue.svg)](#)
[![React Version](https://img.shields.io/badge/React-19.0-blue.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An enterprise-grade, real-time AI resource management platform built for large IT service organizations (like TalentSphere AI). It uses semantic natural language embeddings and structured heuristics to match, rank, and allocate employees to client project pipelines, while highlighting talent gaps and course recommendations.

---

## 1. Problem Statement
In large IT service companies with thousands of employees, managers manually search for engineers based on skills, availability, and project histories. This manual mapping is slow, leads to high bench costs, and risks sub-optimal resource allocation.

The **Enterprise AI Workforce Intelligence Platform** automates resource mapping using Sentence Transformers. It matches candidate profiles semantically, forecasts future bench headcounts, generates skill matrices, and bridges talent gaps with Learning & Development (L&D) recommendations.

---

## 2. Technology Stack

### Backend Services
- **FastAPI:** Async, high-performance REST APIs.
- **SQLAlchemy 2.0:** Relational ORM mapping.
- **PostgreSQL:** Production-ready relational storage.
- **PyJWT:** Secure JSON Web Token authentication.
- **Bcrypt:** Password hashing mechanism.
- **Pytest:** Integration testing client suite.

### AI / ML Engine
- **Sentence Transformers:** Local semantic text vector encoding using `all-MiniLM-L6-v2`.
- **Scikit-learn:** Cosine Similarity and TF-IDF offline fallback processing.
- **Pandas:** Tabular analytics processing.
- **pdfplumber & python-docx:** Binary file parser for resume text extraction.

### Frontend Web Client
- **React.js (v19) & TypeScript:** Client-side interface.
- **Tailwind CSS:** Professional slate dark-mode UI.
- **Recharts:** Utilization curves and headcount forecast line charts.
- **Nginx:** Lightweight containerized web server for static assets hosting.

---

## 3. System Architecture Diagram

```mermaid
graph TD
    Client[React + TypeScript Web Client] <-->|JSON REST APIs + JWT| Gateway[FastAPI API Server]
    
    subgraph FastAPI Backend
        Gateway --> Auth[JWT Auth Middleware]
        Gateway --> DB_Service[SQLAlchemy ORM]
        Gateway --> Match_Engine[AI Matching Engine]
    end
    
    subgraph Storage Layer
        DB_Service <--> DB[(PostgreSQL Database)]
    end
    
    subgraph AI Matching & NLP
        Match_Engine --> Embedder[Sentence Transformers / TF-IDF]
        Match_Engine --> Matcher[Cosine Similarity]
        Match_Engine --> Parser[Resume Parser]
    end
```

---

## 4. Entity Relationship (ER) Diagram

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : "belongs to"
    MANAGERS ||--o{ EMPLOYEES : "manages"
    EMPLOYEES ||--o{ EMPLOYEE_SKILLS : "has"
    SKILLS ||--o{ EMPLOYEE_SKILLS : "referenced in"
    EMPLOYEES ||--o{ CERTIFICATIONS : "has"
    
    PROJECTS ||--o{ PROJECT_REQUIREMENTS : "has"
    SKILLS ||--o{ PROJECT_REQUIREMENTS : "referenced in"
    PROJECTS ||--o{ PROJECT_ASSIGNMENTS : "has"
    EMPLOYEES ||--o{ PROJECT_ASSIGNMENTS : "assigned to"
    
    EMPLOYEES ||--o{ TRAINING_RECOMMENDATIONS : "assigned to"
    SKILLS ||--o{ TRAINING_RECOMMENDATIONS : "target skill"
```

---

## 5. Local Installation & Execution

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- Docker & Docker Compose (optional)

### Backend Local Setup
1. Navigate to the backend folder:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Recreate database schemas and seed mock enterprise data:
   ```bash
   python -m app.db.seed
   ```
5. Run the server using Uvicorn:
   ```bash
   uvicorn app.main:app --reload
   ```
   *The Swagger interactive documentation will be available at [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs).*

### Frontend Local Setup
1. Navigate to the frontend folder:
   ```bash
   cd ../frontend
   ```
2. Install npm packages:
   ```bash
   npm install --legacy-peer-deps
   ```
3. Start the Vite dev server:
   ```bash
   npm run dev
   ```
   *The web app will run at [http://localhost:5173](http://localhost:5173).*

---

## 6. Docker Containerization (Multi-Service Deploy)

Build and boot the entire stack (PostgreSQL, FastAPI Backend, and Nginx React Frontend) in one command:
```bash
docker-compose up --build
```
- **Web App URL:** [http://localhost:3000](http://localhost:3000)
- **API Swagger URL:** [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)

---

## 7. Testing Coverage
Run the automated testing suite covering Authentication, CRUD schemas, and the AI matching endpoints:
```bash
cd backend
.venv\Scripts\pytest
```

---

## 8. Detailed Architectural Documentation
For in-depth software architectural design reviews, please check:
- [Software Requirements Specification (SRS)](docs/srs.md)
- [High Level Design (HLD)](docs/hld.md)
- [Low Level Design (LLD)](docs/lld.md)
- [Database Schema Design](docs/database_design.md)
- [REST API Specification](docs/api_documentation.md)

---

## 9. Future Enhancements
- **Multi-tenant isolation:** Support client space segmentations.
- **Skill Graph NLP:** Enable synonyms mappings (e.g. mapping "AI" and "Deep Learning" as sub-categories).
- **Auto-Sync Certifications:** Integrate Credly/AWS APIs for automated certification validations.

---

## 10. License
Distributed under the MIT License. See `LICENSE` for more information.
