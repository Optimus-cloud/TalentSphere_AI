# High Level Design (HLD)
## Project Name: Enterprise AI Workforce Intelligence Platform

---

## 1. System Architecture Diagram

```mermaid
graph TD
    Client[React + TypeScript SPA] <-->|JSON REST APIs + JWT| Gateway[FastAPI Router Gateway]
    
    subgraph Backend API Services
        Gateway --> Auth[JWT Auth Middleware]
        Gateway --> Router[Resource Controllers]
        Router --> ORM[SQLAlchemy Core ORM]
        Router --> AI[AI Matching Engine]
    end
    
    subgraph Storage & NLP Services
        ORM <--> DB[(PostgreSQL Database)]
        AI --> ST[Sentence Transformers Embedding Model]
        AI --> SK[Scikit-learn Similarity Engine]
        AI --> Parser[PDF / DOCX Resume Parser]
    end
```

---

## 2. Component Design

### 2.1 Web Layer (React Client)
The presentation layer is decoupled and built on React, TypeScript, and Tailwind CSS. Static assets are bundled using Vite and served via an Nginx container. It utilizes local storage to persist the JWT bearer token.

### 2.2 Application Layer (FastAPI)
 FastAPI acts as the gateway API server. It receives requests, validates schemas using Pydantic, applies role-based access checks (RBAC), and coordinates execution between the DB ORM and the AI Matching Engine.

### 2.3 Storage Layer (PostgreSQL)
PostgreSQL handles persistent structures, containing all employee profiles, skills inventories, projects, assignments, and audit logs. Database connections are managed via a connection pool.

### 2.4 AI Layer (NLP & Vector Embeddings)
- **Sentence Transformers:** Generates dense vector representations (384 dimensions) using `all-MiniLM-L6-v2`.
- **Scikit-learn:** Computes Cosine Similarity and TF-IDF fallback vectors.
- **Parser:** Reads docx/pdf streams and scans for contact data and skills mappings.

---

## 3. Sequence Flow Diagram: Recommendation Matching

```mermaid
sequenceDiagram
    actor RM as Resource Manager
    participant API as FastAPI Gateway
    participant AI as AI Matching Engine
    participant DB as PostgreSQL Database
    
    RM ->> API: Request Recommendations (project_id, JWT)
    API ->> API: Validate Token & Role (RM / Admin)
    API ->> DB: Fetch Project Requirements
    DB -->> API: Return Requirements & Weights
    API ->> DB: Fetch Employees (role=Employee)
    DB -->> API: Return Employee List & Profiles
    API ->> AI: Compute Matches (Project Profile, Employees)
    AI ->> AI: Vectorize Text & Compute Cosine Similarity
    AI ->> AI: Calculate Structured Score Gaps & Course Recs
    AI -->> API: Return Ranked Candidates
    API -->> RM: Return JSON Recommendation Feed
```

---

## 4. Deployment Topology Diagram (AWS Ready)

```mermaid
graph LR
    User[Client Browser] -->|HTTPS| ALB[Application Load Balancer]
    ALB -->|Port 80| ECS_Web[ECS Fargate - Nginx / React Container]
    ALB -->|Port 8000| ECS_API[ECS Fargate - FastAPI Container]
    ECS_API <--> RDS[(Amazon RDS PostgreSQL)]
```
