# Debugging Walkthrough

This document outlines the step-by-step debugging process used to diagnose and fix intermittent failures in the multi-step agent workflow.

## Symptoms Observed

1. **Random Hangs**: The pipeline would sometimes run indefinitely without returning an error or output.
2. **Malformed Output Errors (Downstream)**: Downstream consumers of the pipeline would crash claiming missing keys (e.g., `email`).
3. **Silent Logic Errors**: The pipeline would successfully return, but the data was incorrect (contact information was populated with the user's name instead of their email).

## Step-by-Step Diagnostic Process

### 1. Implementing Observability
**What I checked first:** I could not diagnose the issues because `broken_pipeline.py` only used standard `print` statements with no timing or state information.
**Tool Used:** Structured Logging (`logging` module configured with JSON formatting).
**Action:** I injected logs at the start and end of every step, logging `user_id`, `latency_ms`, and the exact `raw_json` payloads received. 

### 2. Isolating the Hang (Timeout Issue)
**Diagnosis:** 
- By observing the structured logs, I saw `{"step": "pipeline", "message": "Fetching data for user 999..."}`. 
- The next log line indicating completion never arrived.
- Because there was no latency metric recorded and no exception, it was clear the network socket was hanging indefinitely.
**Fix:** Introduced explicit timeouts to the network request and wrapped it in a retry loop (see `fetch_data_from_api_with_retry`).

### 3. Isolating Malformed Outputs (JSON Syntax Error)
**Diagnosis:**
- During some runs, the pipeline crashed completely with a `JSONDecodeError: Expecting ',' delimiter: line 1 column 58 (char 57)`.
- Tracing the logs, I saw the raw payload logged in Step 1 was `{"name": "Alice", "age": 30, "email": "alice@example.com"` (missing the closing brace).
- Because `parse_and_validate_output` used `json.loads` without a `try/except` block, it failed ungracefully, tearing down the entire pipeline rather than handling the bad output (e.g. by retrying or logging a structured error).
**Fix:** Introduced robust `try/except` blocks around `json.loads` and added `pydantic`. By defining a strict `UserData` model, the pipeline now catches both JSON syntax errors and missing schema fields, returning a clean structured error or allowing for a retry.

### 4. Isolating Silent Logic Errors (Wrong Data Mapping & Missing Fields)
**Diagnosis:**
- On several runs, the pipeline executed successfully start-to-finish without crashing. No errors, no timeouts.
- However, inspecting the output payload: `{"first_name": "Bob", "user_age": 25, "contact": "Bob"}` or `{"first_name": "Charlie", "user_age": 35, "contact": "Charlie"}`.
- Tracing the inputs via logs, I observed two variants of this silent bug:
  1. The API returned data missing the `email` field entirely. The parsing step didn't care, but `process_data` fell back to silently mapping the `name` into the `contact` field to avoid throwing a `KeyError`.
  2. The API returned a valid `email` (e.g. `charlie@example.com`), but the mapping function mistakenly ignored it and grabbed `"name"` anyway.
**Fix:** Corrected the mapping logic to strictly use `data.email`. Furthermore, the introduction of Pydantic in the parsing step prevents variant #1 from ever reaching `process_data`—if `email` is missing, Pydantic immediately halts the flow with a `ValidationError`.

## "Before" and "After" Fixes

### Fix 1: Timeouts and Retries
*Before:*
```python
def fetch_data_from_api():
    # requests.get(url) -> hangs forever if server drops connection
```
*After:*
```python
def fetch_data_from_api_with_retry():
    # Wrapped in retry loop
    # requests.get(url, timeout=2) -> raises TimeoutError, caught and retried
```

### Fix 2: Pydantic Validation & Error Handling
*Before:*
```python
data = json.loads(raw_json) # Crashes ungracefully on syntax error
# Missing fields pass through silently
```
*After:*
```python
class UserData(BaseModel):
    name: str
    age: int
    email: str

try:
    data_dict = json.loads(raw_json)
    validated_data = UserData(**data_dict) # Explodes cleanly if fields missing
except json.JSONDecodeError as e:
    logger.error(f"JSON Decode Error: {e}")
    raise
```

### Fix 3: Logic Fix
*Before:*
```python
"contact": data.get("name") # SILENT BUG
```
*After:*
```python
"contact": data.email # CORRECT
```
