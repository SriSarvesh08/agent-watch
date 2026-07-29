import pytest
from pydantic import ValidationError
import sys
import os
import importlib.util

# Dynamically import the module since the folder name has a hyphen
module_name = 'fixed_pipeline'
module_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'part2-debugging', 'fixed_pipeline.py')

spec = importlib.util.spec_from_file_location(module_name, module_path)
fixed_pipeline = importlib.util.module_from_spec(spec)
sys.modules[module_name] = fixed_pipeline
spec.loader.exec_module(fixed_pipeline)

def test_parse_and_validate_output_success():
    raw_json = '{"name": "Alice", "age": 30, "email": "alice@example.com"}'
    result = fixed_pipeline.parse_and_validate_output(raw_json)
    assert result.name == "Alice"
    assert result.age == 30
    assert result.email == "alice@example.com"

def test_parse_and_validate_output_failure():
    # Missing email
    raw_json = '{"name": "Bob", "age": 25}'
    with pytest.raises(ValidationError):
        fixed_pipeline.parse_and_validate_output(raw_json)

def test_process_data():
    user = fixed_pipeline.UserData(name="Charlie", age=35, email="charlie@example.com")
    result = fixed_pipeline.process_data(user)
    assert result["first_name"] == "Charlie"
    assert result["user_age"] == 35
    assert result["contact"] == "charlie@example.com" # Verifying the silent bug is fixed
