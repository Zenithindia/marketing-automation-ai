import pandas as pd
import numpy as np
import pickle
import os
from sklearn.ensemble import RandomForestRegressor  # <-- Changed to Regressor!
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error     # <-- Accuracy doesn't work for regression

def generate_synthetic_data(num_users=500):
    """Generates fake historical user data with dynamic target discounts."""
    np.random.seed(42)
    data = []
    
    for _ in range(num_users):
        total_events = np.random.randint(1, 50)
        total_cart_value = np.round(np.random.uniform(500.0, 5000.0), 2)
        abandoned_carts = np.random.randint(0, 5)
        
        # REGRESSION LOGIC: Teach the AI how much discount to give
        # ROBUST REGRESSION LOGIC: Catch all edge cases
        if abandoned_carts >= 3 and total_cart_value >= 1800:
            target_discount = 15.0
        elif abandoned_carts >= 2 and total_cart_value >= 1200:
            target_discount = 10.0
        elif abandoned_carts >= 1 and total_cart_value >= 800:
            target_discount = 5.0
        else:
            target_discount = 0.0
            
        data.append([total_events, total_cart_value, abandoned_carts, target_discount])
        
    return pd.DataFrame(data, columns=["total_events", "total_cart_value", "abandoned_carts", "target_discount"])

def train_and_save_model():
    print("Generating synthetic regression data...")
    df = generate_synthetic_data()
    
    X = df[["total_events", "total_cart_value", "abandoned_carts"]]
    y = df["target_discount"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Random Forest Regressor...")
    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X_train, y_train)
    
    # Test accuracy using Mean Absolute Error
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    print(f"Model trained! Mean Absolute Error: AI is off by an average of {mae:.2f}%")
    
    # Save the model
    os.makedirs("ml_engine/saved_models", exist_ok=True)
    with open("ml_engine/saved_models/propensity_model.pkl", "wb") as f:
        pickle.dump(model, f)
    print("Model saved to ml_engine/saved_models/propensity_model.pkl")

if __name__ == "__main__":
    train_and_save_model()