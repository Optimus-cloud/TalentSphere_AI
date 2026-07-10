# Technical Interview & System Design Preparation Guide
## Project: Enterprise AI Workforce Intelligence Platform

---

## 1. System Design & Architectural Highlights

### 1.1 Multi-Tier Architecture
- **Web Frontend (Presentation):** React 19 (TypeScript), Tailwind CSS. Handled as a containerized static asset compilation served by Nginx.
- **REST API (Gateway Application):** Python, FastAPI, Uvicorn. Uses async event loops for high-concurrency requests.
- **Storage Tier (Data):** PostgreSQL 15. Provides normalized structure (3NF) to support transaction security.
- **NLP & AI Engine:** Sentence Transformers (`all-MiniLM-L6-v2`) generating 384-dimensional dense vector embeddings. Incorporates a local TF-IDF (Scikit-learn) fallback mechanism to survive external service or Hugging Face outages.

---

## 2. Business Value & Trade-Offs

### 2.1 Business Value
1. **Operating Margin Optimization:** Reduces bench idle costs by matching unallocated resources to project requirements in minutes instead of weeks.
2. **Delivery Quality Assurance:** Ensures allocations are based on exact technical fits rather than word-of-mouth recommendations.
3. **Training & Retention Alignment:** Detects talent deficits in project pipelines and automatically prescribes Udemy/Coursera modules to upskill existing staff.

### 2.2 Engineering Trade-Offs
- **Local Embeddings Model vs. OpenAI API:** 
  - *Trade-off:* We chose a local `all-MiniLM-L6-v2` transformer model (approx 120MB memory).
  - *Rationale:* It runs 100% locally on CPU without API usage charges or outbound HTTP network dependencies, which is critical in secure enterprise environments (such as bank clients or government project segments). The trade-off is minor representation accuracy compared to a massive GPT-4 model, which is mitigated by our hybrid structured overlap scoring.
- **Relational PostgreSQL vs. Vector Database (e.g. pgvector, Pinecone):**
  - *Trade-off:* We perform similarity matches by loading candidate vector profiles and computing Cosine Similarity in Python memory.
  - *Rationale:* For under 10,000 resources, computing similarity in-memory is extremely fast (< 50ms) and avoids the operational overhead of spinning up and paying for an external vector database. As the workforce grows past 50,000, we would transition to PostgreSQL `pgvector` index queries.

---

## 3. Scalability & Cloud Ready Path
- **Horizontal Scaling:** FastAPI services run stateless inside Docker, enabling auto-scaling on AWS ECS Fargate or Kubernetes (EKS) behind an ALB.
- **Read-Heavy Caching:** Integrate Redis to cache employee skill matrices and project match results.
- **Database Scaling:** Transition PostgreSQL to Amazon RDS with Multi-AZ deployment and read replicas to offload read-heavy dashboard queries.

---

## 4. Key Interview Q&A

### Q1: How does your AI matching algorithm calculate the final recommendation score?
**Answer:** It uses a hybrid scoring mechanism combining unstructured and structured data:
- **Semantic Text Similarity (40%):** Compares dense text profiles of the employee and the project requirements.
- **Structured Skill Match (40%):** Matches specific skills, boosting the score if the candidate's proficiency level and experience years meet or exceed the project's minimum requirements.
- **Workforce Experience (10%):** Scales based on total career years.
- **Availability (10%):** Filters out fully allocated resources (100% busy) and favors available bench resources.

### Q2: What happens if the backend server loses internet connectivity? Does the AI matching break?
**Answer:** No. We designed the matching service with a local fallback. If the backend fails to load or connect to Hugging Face to generate SentenceTransformer embeddings, it catches the exception and falls back to a local Scikit-learn TF-IDF Vectorizer with Cosine Similarity. This ensures the matching router remains 100% functional offline.

### Q3: How do you handle database concurrency and allocation constraints when multiple managers try to assign the same employee?
**Answer:** We enforce standard relational database constraints. Additionally, when a project assignment is created, the system queries the sum of active allocation percentages for that employee. If the total allocated percentage reaches 100%, their status is updated to "Fully Allocated," preventing double-allocations unless explicitly approved for fractional support.
