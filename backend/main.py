# FastAPI application entry point
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List
import sys
import os

from backend.schemas import EventCreate, EventResponse, AdminApproval, FinalCampaign
from ml_engine.predict import decide_marketing_action
from llm_agent.generator import generate_marketing_copy

app = FastAPI(title="Marketing Automation API")

# Add root folder to path so FastAPI can find ml_engine and llm_agent
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Enable CORS so our Streamlit frontend can communicate with this backend later
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory "database" for the prototype
events_db = []
approvals_db = {}
event_id_counter = 1

# --- NEW HELPER FUNCTION ---
def get_current_cart_value(user_id: str) -> float:
    """Helper function to get the value of the ACTIVE cart, ignoring old abandoned items."""
    user_events = [e for e in events_db if e["user_id"] == user_id]
    relevant_events = [e for e in user_events if e["event_type"] in ["add_to_cart", "abandoned_cart"]]
    
    if not relevant_events:
        return 0.0
        
    # We only take the value of the VERY LAST event to prevent double-counting!
    return relevant_events[-1].get("value", 0.0)

# --- CORE TRACKING ENDPOINTS ---

@app.post("/track-event", response_model=EventResponse)
async def track_event(event: EventCreate):
    """Receives a user action and stores it."""
    global event_id_counter
    
    # Convert Pydantic model to dict and add server-side data
    new_event = event.model_dump()
    new_event["id"] = event_id_counter
    new_event["timestamp"] = datetime.now()
    
    events_db.append(new_event)
    event_id_counter += 1
    
    return new_event

@app.get("/events", response_model=List[EventResponse])
async def get_all_events():
    """Returns all tracked events (Useful for debugging/dashboard)."""
    return events_db

@app.get("/users/{user_id}/stats")
async def get_user_stats(user_id: str):
    """Aggregates a user's behavior to feed into the ML model later."""
    user_events = [e for e in events_db if e["user_id"] == user_id]
    
    if not user_events:
        raise HTTPException(status_code=404, detail="User not found")
        
    # FIXED: Use active session value instead of lifetime value
    current_value = get_current_cart_value(user_id)
    
    # Count how many times they did each action
    event_counts = {}
    for e in user_events:
        e_type = e["event_type"]
        event_counts[e_type] = event_counts.get(e_type, 0) + 1
        
    return {
        "user_id": user_id,
        "total_events": len(user_events),
        "total_cart_value": current_value,
        "behavior_summary": event_counts
    }

# --- ADMIN CONTROL PANEL ENDPOINTS ---

@app.get("/admin/analyze/{user_id}")
def run_ai_analysis(user_id: str):
    """Step 1: Admin clicks 'Analyze'. Backend runs the ML model."""
    user_events = [e for e in events_db if e["user_id"] == user_id]
    if not user_events:
        return {"error": "User not found"}
        
    # FIXED: Use active session value
    current_val = get_current_cart_value(user_id)
    abandoned_carts = sum(1 for e in user_events if e["event_type"] == "abandoned_cart")
    
    stats = {
        "user_id": user_id,
        "total_events": len(user_events),
        "total_cart_value": current_val,
        "behavior_summary": {"abandoned_carts": abandoned_carts}
    }
    
    ml_decision = decide_marketing_action(stats)
    
    return {
        "user_stats": stats,
        "ai_prediction": ml_decision
    }

@app.get("/admin/eligible-users")
def get_eligible_users():
    """1st Interface: Shows list of active users and the AI's suggested discount for each."""
    all_users = list(set([e["user_id"] for e in events_db]))
    
    eligible_list = []
    for uid in all_users:
        if uid not in approvals_db:
            user_events = [e for e in events_db if e["user_id"] == uid]
            
            # FIXED: Use active session value
            current_val = get_current_cart_value(uid)
            abandoned = sum(1 for e in user_events if e["event_type"] == "abandoned_cart")
            
            stats = {
                "user_id": uid,
                "total_events": len(user_events),
                "total_cart_value": current_val,
                "behavior_summary": {"abandoned_carts": abandoned}
            }
            
            ml_decision = decide_marketing_action(stats)
            
            eligible_list.append({
                "user_id": uid, 
                "total_value": current_val, 
                "abandoned_carts": abandoned,
                "ai_suggested_discount": ml_decision.get("ai_recommended_discount", "0%"),
                "recommended_action": ml_decision.get("recommended_action")
            })
            
    return {"eligible_users": eligible_list}

@app.get("/admin/approved-discounts")
def get_approved_discounts():
    """2nd Interface: Shows all users and the discounts the owner has finalized."""
    return {"approved_campaigns": approvals_db}

@app.post("/admin/save-approval/{user_id}")
def save_admin_approval(user_id: str, approval: AdminApproval):
    """Saves the manually edited/approved discount to the history log."""
    approvals_db[user_id] = {
        "final_discount": f"{approval.approved_discount}%",
        "context": approval.context,
        "status": "Ready to Send"
    }
    return {"message": f"Discount for {user_id} saved successfully."}

@app.post("/admin/generate-draft/{user_id}")
def generate_draft(user_id: str, approval: AdminApproval):
    """Feeds the Admin's choice into the LLM to write the email copy."""
    action = f"SEND_{approval.approved_discount}_PERCENT_DISCOUNT" if approval.approved_discount > 0 else "DO_NOTHING"
    return generate_marketing_copy({"user_id": user_id, "recommended_action": action, "context": approval.context})