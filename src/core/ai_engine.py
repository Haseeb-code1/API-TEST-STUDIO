import ollama
from typing import List, Dict, Any, Optional
from src.utils.exceptions import AIException

class AIEngine:
    """Interface for local AI analysis using Ollama and Phi-3 Mini."""
    
    def __init__(self, model: str = "phi3:mini"):
        self.model = model
        self._check_model_available()

    def _check_model_available(self):
        try:
            models = ollama.list()
            # ollama.list() might return a dict or a list depending on version
            model_names = []
            if isinstance(models, dict) and 'models' in models:
                model_names = [m['name'] for m in models['models']]
            elif hasattr(models, 'models'):
                model_names = [m.model for m in models.models]
            
            if not any(self.model in name for name in model_names):
                print(f"Warning: Model '{self.model}' not found in Ollama. Available: {model_names}")
        except Exception as e:
            print(f"Error connecting to Ollama: {e}")

    def explain_issue(self, issue_message: str, code_snippet: Optional[str] = None) -> str:
        """Ask AI to explain a specific code issue."""
        prompt = f"Explain the following code issue and why it should be fixed:\nIssue: {issue_message}"
        if code_snippet:
            prompt += f"\nCode Context:\n```python\n{code_snippet}\n```"
        
        return self._generate(prompt)

    def suggest_refactoring(self, code_snippet: str, issues: List[str]) -> str:
        """Ask AI to suggest refactored code."""
        issues_str = "\n".join([f"- {i}" for i in issues])
        prompt = (
            f"Refactor the following Python code to address these issues:\n{issues_str}\n\n"
            f"Original Code:\n```python\n{code_snippet}\n```\n\n"
            f"Please provide the refactored code and a brief explanation of changes."
        )
        return self._generate(prompt)

    def generate_test_cases(self, code_snippet: str) -> str:
        """Ask AI to generate pytest test cases for the code."""
        prompt = (
            f"Generate comprehensive pytest test cases for the following Python code:\n"
            f"```python\n{code_snippet}\n```\n\n"
            f"Include edge cases and positive/negative tests."
        )
        return self._generate(prompt)

    def _generate(self, prompt: str) -> str:
        try:
            response = ollama.generate(model=self.model, prompt=prompt)
            return response.get('response', "No response from AI.")
        except Exception as e:
            return f"Error communicating with AI engine: {str(e)}"
