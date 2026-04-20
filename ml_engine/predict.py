import pickle
import pandas as pd
import os

model_path = "ml_engine/saved_models/propensity_model.pkl"
model = None

if os.path.exists(model_path):
    with open(model_path, "rb") as f:
        model = pickle.load(f)

def decide_marketing_action(user_stats: dict):
    if model is None:
        return {"error": "Model not trained yet."}
        
    total_events = user_stats.get("total_events", 0)
    total_cart_value = user_stats.get("total_cart_value", 0.0)
    behavior = user_stats.get("behavior_summary", {})
    abandoned_carts = behavior.get("abandoned_carts", behavior.get("abandoned_cart", 0))
    input_data = pd.DataFrame([{
        "total_events": total_events,
        "total_cart_value": total_cart_value,
        "abandoned_carts": abandoned_carts
    }])
    
    # REGRESSION PREDICTION: Get the exact discount number
    raw_discount_prediction = model.predict(input_data)[0]
    
    # Round to a clean whole number
    predicted_discount = int(round(raw_discount_prediction))
    
    # Dynamic Decision Logic
    if predicted_discount >= 5:
        # It dynamically creates the string: "SEND_7_PERCENT_DISCOUNT" or "SEND_12_PERCENT_DISCOUNT"
        action = f"SEND_{predicted_discount}_PERCENT_DISCOUNT"
    else:
        action = "DO_NOTHING"
        
    return {
        "user_id": user_stats.get("user_id"),
        "ai_recommended_discount": f"{predicted_discount}%", # New metric for the UI
        "recommended_action": action,
        "context": f"Cart Value: ${total_cart_value}, Abandoned Carts: {abandoned_carts}, AI Recommended Discount: {predicted_discount}%"
    }