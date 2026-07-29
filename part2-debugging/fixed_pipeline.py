import time
import json
import logging
from pydantic import BaseModel, ValidationError
from typing import Optional

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "step": "%(name)s", "message": "%(message)s"}'
)
logger = logging.getLogger("pipeline")

# Output Validation Schema using Pydantic
class UserData(BaseModel):
    name: str
    age: int
    email: str

def fetch_data_from_api_with_retry(user_id: int, max_retries: int = 3, timeout: int = 2):
    """Mocks an API call with timeouts and retries."""
    logger.info(f"Fetching data for user {user_id}", extra={"user_id": user_id})
    start_time = time.time()
    
    for attempt in range(max_retries):
        try:
            # FIX: Adding simulated timeout logic
            # In a real requests call: requests.get(url, timeout=timeout)
            if user_id == 999 and attempt < 2:
                # Simulate a timeout by checking elapsed time
                time.sleep(timeout + 1)
                raise TimeoutError(f"Request timed out after {timeout} seconds.")
                
            if user_id == 888:
                return '{"name": "Bob", "age": 25}'
                
            latency = time.time() - start_time
            logger.info(f"Fetch successful", extra={"latency_ms": round(latency * 1000, 2)})
            return '{"name": "Charlie", "age": 35, "email": "charlie@example.com"}'
            
        except TimeoutError as e:
            logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying...")
            if attempt == max_retries - 1:
                logger.error("Max retries reached. Failing.")
                raise

def parse_and_validate_output(raw_json: str) -> UserData:
    """Parses JSON with strict schema validation."""
    logger.info("Parsing and validating API output...")
    try:
        data_dict = json.loads(raw_json)
        # FIX: Validate using Pydantic schema
        validated_data = UserData(**data_dict)
        logger.info("Validation successful")
        return validated_data
    except ValidationError as e:
        logger.error(f"Validation Error: malformed JSON structure: {e.json()}")
        raise
    except json.JSONDecodeError as e:
        logger.error(f"JSON Decode Error: {e}")
        raise

def process_data(data: UserData) -> dict:
    """Processes the validated user data."""
    logger.info("Processing data...")
    # FIX: Corrected silent logic error, mapping 'contact' to 'email' instead of 'name'
    processed = {
        "first_name": data.name,
        "user_age": data.age,
        "contact": data.email # FIXED!
    }
    logger.info("Data processing complete")
    return processed

def run_pipeline(user_id: int):
    logger.info(f"--- Starting Pipeline for User {user_id} ---")
    try:
        raw_data = fetch_data_from_api_with_retry(user_id)
        validated_data = parse_and_validate_output(raw_data)
        final_output = process_data(validated_data)
        logger.info(f"Pipeline Success: {json.dumps(final_output)}")
        return final_output
    except Exception as e:
        logger.error(f"Pipeline Failed for User {user_id}: {e}")
        return None

if __name__ == "__main__":
    # Test cases:
    
    # 1. Normal run (Fixes the silent bug, contact is now charlie@example.com)
    print("\n[TEST 1: Normal Execution]")
    run_pipeline(123)
    
    # 2. Malformed output (Pydantic will catch the missing email and raise an error rather than silently proceeding)
    print("\n[TEST 2: Malformed Output Validation]")
    run_pipeline(888)
    
    # 3. Timeout bug (Will now retry and eventually fail gracefully or succeed instead of hanging forever)
    print("\n[TEST 3: Timeout Handling]")
    try:
        run_pipeline(999)
    except Exception:
        pass
