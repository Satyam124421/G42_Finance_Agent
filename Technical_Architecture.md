# Technical Architecture: Financial Intelligence Agent (G42-FI)

### 1. System Design & Orchestration
- **Framework:** Developed using **LangGraph**, providing a stateful, directed acyclic graph (DAG) architecture.
- **Logic Gate:** The agent utilizes a "Validator" node with built-in **Exception Handling**.
- **State Management:** Uses a `TypedDict` schema to track invoice data, validation status, and escalation triggers across the workflow lifecycle.

### 2. LLM & Inference Engine
- **Model:** **Llama-3.3-70b-versatile** (Large Language Model).
- **Provider:** Hosted via **Groq Inference Engine** for ultra-low latency (<2s) financial processing.
- **Configuration:** Deterministic output enabled via `temperature=0` to ensure audit consistency.

### 3. Boundary Conditions & Security
- **Escalation Logic:** Hard-coded triggers for "Unknown Vendors" and "High Value" (>$10k) thresholds.
- **Authentication:** Secure API management via `.env` environment variables (Industry Standard).
- **Data Privacy:** Zero-retention processing; sensitive data is analyzed in-memory and cleared after the state transition.

### 4. Audit Traceability (Explainability)
- **Persistent Logging:** Every transaction generates a timestamped entry in `audit_log.txt`.
- **Reasoning Path:** The agent provides a "Step-by-Step" justification for every 'ESCALATED' or 'APPROVED' status, meeting G42's requirement for **Explainable AI**.
