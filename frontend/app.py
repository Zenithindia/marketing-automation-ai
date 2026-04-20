import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Admin AI Control", layout="wide")

# --- SIDEBAR: SIMULATE TRAFFIC ---
with st.sidebar:
    st.header("🚀 Traffic Simulator")
    sim_user = st.text_input("User ID", value="user_123")
    sim_val = st.number_input("Cart Value (₹)", value=1000)
    
    if st.button("Simulate Abandoned Cart"):
        payload = {"user_id": sim_user, "event_type": "abandoned_cart", "item_id": "prod_1", "value": sim_val}
        requests.post(f"{API_URL}/track-event", json=payload)
        st.success("Event Tracked!")

# --- MAIN ADMIN DASHBOARD ---
st.title("🛡️ Owner's Admin Command Center")

tab1, tab2 = st.tabs(["📋 Pending Approvals", "✅ Approval History"])

with tab1:
    st.subheader("Users Awaiting Review")
    try:
        res = requests.get(f"{API_URL}/admin/eligible-users")
        eligible_users = res.json().get("eligible_users", [])
        
        if not eligible_users:
            st.info("No pending users. Sit back and relax!")
        else:
            for user in eligible_users:
                with st.expander(f"Review: {user['user_id']} (₹{user['total_value']})", expanded=True):
                    c1, c2 = st.columns([1, 1])
                    with c1:
                        st.metric("AI Suggestion", user['ai_suggested_discount'])
                        st.write(f"Total Abandoned Carts: {user['abandoned_carts']}")
                    
                    with c2:
                        current_ai_val = int(user['ai_suggested_discount'].replace('%',''))
                        admin_val = st.slider(f"Final Discount for {user['user_id']}", 0, 25, current_ai_val, key=f"s_{user['user_id']}")
                        
                        if st.button("Confirm & Save", key=f"b_{user['user_id']}"):
                            approval_payload = {"approved_discount": admin_val, "context": "Owner approved via Panel"}
                            requests.post(f"{API_URL}/admin/save-approval/{user['user_id']}", json=approval_payload)
                            st.rerun()
    except Exception as e:
        st.error(f"Error connecting to backend: {e}")

with tab2:
    st.subheader("Approval History Log")
    try:
        log_res = requests.get(f"{API_URL}/admin/approved-discounts")
        approvals = log_res.json().get("approved_campaigns", {})
        if approvals:
            df = pd.DataFrame.from_dict(approvals, orient='index')
            st.table(df)
        else:
            st.write("No history available.")
    except:
        st.error("Could not load history.")