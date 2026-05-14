import pytest
import sys
import os

# Add src to sys.path for testing
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

@pytest.fixture
def sample_python_code():
    return """
def calculate_sum(a, b):
    # This is a comment
    result = a + b
    if result > 100:
        return 100
    return result

class UserProfile:
    def __init__(self, name):
        self.name = name
"""

@pytest.fixture
def complex_code():
    return """
def complex_function(items):
    total = 0
    for item in items:
        if item.is_valid():
            for i in range(10):
                total += i
        elif item.is_special:
            total -= 1
    return total
"""
