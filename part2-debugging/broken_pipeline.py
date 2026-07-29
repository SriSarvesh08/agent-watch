import time
import json
import random

def fetch_data_from_api(user_id: int):
    """Mocks an external API call that randomly hangs, returns malformed data, or succeeds."""
    print(f"[Step 1] Fetching data for user {user_id}...")
    
    roll = random.random()
    
    # 1. Timeout Failure (~15% chance)
    if roll < 0.15:
        # In a real production scenario, this represents a network call (like requests.get) 
        # that hangs because no timeout= parameter was set. We simulate this with a 3 second sleep.
        print("[Step 1] Network issue: request hanging because no timeout was configured...")
        time.sleep(3) 
        # After hanging, let's say the server finally drops the connection or returns nothing
        raise ConnectionError("Server closed connection after long delay.")
        
    # 2. Malformed Output Failure (~15% chance)
    elif roll < 0.30:
        print("[Step 1] Returning malformed JSON (missing closing brace)...")
        # Broken JSON: missing the closing brace
        return '{"name": "Alice", "age": 30, "email": "alice@example.com"' 
        
    # 3. Silent Bug trigger (~15% chance)
    elif roll < 0.45:
        print("[Step 1] Returning data missing the 'email' field...")
        # Valid JSON, but missing the expected 'email' field which causes silent logic bugs later
        return '{"name": "Bob", "age": 25}'
        
    # 4. Success (~55% chance)
    else:
        return '{"name": "Charlie", "age": 35, "email": "charlie@example.com"}'

def parse_and_validate_output(raw_json: str):
    """Parses JSON without strict validation."""
    print("[Step 2] Parsing API output...")
    # Bug 2: No schema validation and no exception handling for JSON errors. 
    # If the JSON is malformed (e.g. missing brace), this throws an ugly unhandled exception.
    data = json.loads(raw_json)
    return data

def process_data(data: dict):
    """Processes the user data."""
    print("[Step 3] Processing data...")
    # Bug 3: Silent logic error. 
    # If 'email' is missing, data.get("email") returns None. 
    # But wait, let's make the silent bug more insidious: mapping 'contact' to 'name' instead of 'email' 
    # IF the email is missing, we just silently fall back to name, which is wrong business logic!
    contact_info = data.get("email")
    if not contact_info:
        # SILENT BUG: silently inserting the wrong data type instead of failing!
        contact_info = data.get("name") 
        
    processed = {
        "first_name": data.get("name"),
        "user_age": data.get("age"),
        "contact": contact_info 
    }
    return processed

def run_pipeline(user_id: int):
    print(f"\n--- Running Pipeline for User {user_id} ---")
    try:
        raw_data = fetch_data_from_api(user_id)
        parsed_data = parse_and_validate_output(raw_data)
        final_output = process_data(parsed_data)
        print("Pipeline Output:", final_output)
        return final_output
    except Exception as e:
        print(f"Pipeline Crashed: {type(e).__name__}: {e}")
        return None

if __name__ == "__main__":
    print("Running intermittent pipeline 10 times...")
    for i in range(1, 11):
        run_pipeline(i)
