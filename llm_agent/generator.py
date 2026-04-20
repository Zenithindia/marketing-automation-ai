# LangChain pipeline to build emails
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from langchain_community.llms import Ollama
from llm_agent.prompts import email_prompt_template

# Initialize the connection to your local Ollama model
# Ensure Ollama is running in the background before executing this!
llm = Ollama(model="qwen2.5:3b")

# Create a LangChain pipeline (Prompt -> LLM)
copywriter_chain = email_prompt_template | llm

def generate_marketing_copy(decision_result: dict):
    """
    Takes the output from the ML Decision Engine and generates an email.
    """
    print(f"🤖 Asking Qwen 2.5 to write copy for {decision_result['user_id']}...")
    
    action = decision_result.get("recommended_action")
    context = decision_result.get("context")
    
    if action == "DO_NOTHING" or "error" in decision_result:
        return {"subject": "N/A", "body": "No action needed for this user."}

    # Run the LLM
    try:
        response = copywriter_chain.invoke({
            "action": action,
            "context": context
        })
        
        # Simple parser to separate Subject and Body
        lines = response.split('\n')
        subject = "Your Special Offer!"
        body = response
        
        for line in lines:
            if line.startswith("SUBJECT:"):
                subject = line.replace("SUBJECT:", "").strip()
            elif line.startswith("BODY:"):
                # Grab everything after BODY:
                body = response.split("BODY:")[1].strip()
                break
                
        return {
            "subject": subject,
            "body": body,
            "raw_llm_output": response
        }
        
    except Exception as e:
        return {"error": f"Failed to connect to Ollama. Is it running? Details: {str(e)}"}

# Small test block
if __name__ == "__main__":
    # This is the exact output you just got from Stage 2!
    mock_ml_decision = {
        'user_id': 'test_user_99', 
        'probability_to_buy_organically': 40.0, 
        'recommended_action': 'SEND_15_PERCENT_DISCOUNT', 
        'context': 'Cart Value: $150.0, Abandoned Carts: 3'
    }
    
    result = generate_marketing_copy(mock_ml_decision)
    print("\n--- GENERATED EMAIL ---")
    print(f"Subject: {result.get('subject')}")
    print(f"Body: \n{result.get('body')}")
    print("-----------------------")