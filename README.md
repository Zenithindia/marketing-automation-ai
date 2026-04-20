# AI-Powered Marketing Automation & Dynamic Pricing Engine 🤖💳

![Status](https://img.shields.io/badge/Status-Prototype-success)
![Domain](https://img.shields.io/badge/Domain-Full--Stack_Development_%2F_MLOps-blue)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Tech Stack](https://img.shields.io/badge/Tech_Stack-FastAPI_|_Streamlit_|_Scikit--Learn_|_LangChain_|_Qwen-informational)

A full-stack, Human-in-the-Loop (HITL) machine learning system designed to solve the e-commerce discounting dilemma. 

In modern e-commerce, offering a blanket 15% discount for cart abandonment often results in unnecessary revenue loss. This project replaces static discounting with a dynamic, autonomous engine that tracks user behavior to predict the *exact minimum discount* required to save a sale. It leverages predictive Machine Learning (Scikit-Learn) to determine the discount and Generative AI (LangChain + Qwen 2.5) to write hyper-personalized marketing copy, strictly mediated by an administrative Human-in-the-Loop backend.

**Prepared By:** Rupesh

---

## 🛑 The Problem: E-Commerce Discounting Dilemma

Traditional marketing automation relies on rigid, rule-based triggers, leading to two critical business flaws:
1. **Margin Erosion:** High-intent users ("organic buyers" or whales) who simply got distracted are given unconditional discounts they did not need, directly eroding profit margins.
2. **The Lifetime vs. Session Bug:** Standard systems often aggregate historical lifetime additions to calculate cart value. If a user abandoned a ₹3000 item yesterday and a ₹200 item today, legacy systems might trigger a massive discount on the ₹200 item, causing the business to take a net loss on the current transaction.

---

## 🧠 System Architecture

The project is designed as a highly scalable microservice architecture, distinctly separating frontend logic from the AI processing engine across four operational phases:

### 1. The Watcher (FastAPI Event Tracking)
Acts as a silent observer. A robust FastAPI application exposes a `/track-event` endpoint. As users navigate the store, JSON payloads representing actions (`add_to_cart`, `abandoned_cart`) are ingested into an in-memory database.

### 2. The Brain (Machine Learning Engine)
When queried, the backend aggregates the user's active session data (total events, current cart value in Rupees, frequency of abandonment). This is fed into a **Random Forest Regressor** trained on deterministic data, mapping behavioral thresholds to specific discount tiers (0%, 5%, 10%, 15%).

### 3. The Gatekeeper (Admin UI & State Management)
To ensure trust and business safety, the system implements a **Human-in-the-Loop (HITL)** architecture. The AI places recommendations into a "Pending Approvals" queue on a **Streamlit** dashboard. Human admins interact with a slider to review, confirm, or manually override the AI's math before any email is dispatched.

### 4. The Copywriter (Generative AI)
Once a discount is finalized via the Streamlit UI, the system triggers **LangChain**. It interfaces with a locally hosted LLM (**Ollama running Qwen 2.5:3b**) to process the finalized discount percentage and user context, natively drafting a high-converting, urgent email.

---

## 🛠️ Implementation Deep-Dive & Engineering Fixes

### 1. Solving the Session-State Bug
A critical flaw in standard systems is aggregating all historical values. We designed a helper function (`get_current_cart_value`) that strictly isolates and analyzes the *active* session context, preventing the AI from processing historical "ghost data":
```python
# Corrected Logic: Active Session Value
def get_current_cart_value(user_id: str) -> float:
    user_events = [e for e in events_db if e["user_id"] == user_id]
    relevant_events = [e for e in user_events if e["event_type"] in ["add_to_cart", "abandoned_cart"]]
    if not relevant_events: return 0.0
    return relevant_events[-1].get("value", 0.0)
```

### 2. Machine Learning Optimization
The predictive engine uses a `RandomForestRegressor`. We reduced the Mean Absolute Error (MAE) from ~0.47% by shifting from randomized uniform target generation to deterministic thresholds. The training data was explicitly scaled to Indian e-commerce metrics (₹500 to ₹5000) for accurate market reflection.

### 3. API Schema Validation (Pydantic)
Strict data validation ensures that human overrides are properly typed before reaching the LLM or ML engines.
```python
class AdminApproval(BaseModel):
    approved_discount: int
    context: str

class FinalCampaign(BaseModel):
    subject: str
    body: str
```

---

## 🚀 Execution & Deployment Guide

This microservice architecture requires a coordinated startup sequence. You must run the backend, frontend, and LLM server concurrently.

### Prerequisites
* **Python Frameworks:** Python 3.10+, `fastapi`, `uvicorn`, `streamlit`, `scikit-learn`, `pandas`, `numpy`, `langchain-community`, `requests`.
* **Local LLM:** Ollama installed and running locally.

### Step-by-Step Terminal Execution

You will need to open three separate terminal windows.

**Terminal 1: Initialize the LLM Server**
Ollama must be running in the background to serve the Qwen 2.5 model to LangChain.
```bash
ollama serve
# If running for the first time, open a new tab to pull:
# ollama pull qwen2.5:3b
```

**Terminal 2: Start the FastAPI Backend**
Train the ML engine, then start the central router (FastAPI).
```bash
cd path/to/project
python ml_engine/train.py
uvicorn backend.main:app --reload --port 8000
```
> *API interactive Swagger documentation will be available at `http://localhost:8000/docs`*

**Terminal 3: Launch the Streamlit Admin Panel**
Initialize the graphical user interface for the Human-in-the-Loop control center.
```bash
cd path/to/project
python -m streamlit run frontend/app.py
```

### System Workflow Testing
1. Visit `http://localhost:8501` to view the Streamlit admin panel.
2. Use the **Traffic Simulator** sidebar to inject mock events (e.g., an abandoned cart worth ₹2500).
3. Navigate to the **Pending Approvals** tab to view the AI's calculated discount recommendation.
4. Adjust the slider to your desired discount and click **Confirm & Save**.
5. Observe the FastAPI terminal logs to see the LLM generate the custom email draft based on your explicit input.

---

## 🔮 Future Advancements & Scalability

To migrate from a local prototype to an enterprise cloud-native deployment:

* **Database Migration:** Transition volatile RAM structures (`events_db`, `approvals_db`) to a managed **PostgreSQL** database using SQLAlchemy. Implement **Redis** caching for the `get_current_cart_value()` function to ensure ultra-low latency real-time session tracking.
* **Cloud Containerization:** Orchestrate the backend, frontend, and DB using a `docker-compose.yml` architecture for scalable deployment on AWS ECS or Google Cloud Run.
* **Automated Email Dispatch:** Integrate the `/admin/generate-draft` endpoint with a transactional email provider (SendGrid or AWS SES) to route finalized Qwen 2.5 drafts directly to custom inboxes.
* **Advanced Event Funnels:** Expand the ML dataset to include user events like `time_spent_on_page`, `payment_failed`, and `wishlist_addition` to capture deeper behavioral nuance in the Random Forest Regressor.
