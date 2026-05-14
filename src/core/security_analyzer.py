import ast
import re
from typing import List
from src.models.analysis_result import AnalysisResult, Issue

class SecurityAnalyzer:
    """Scans for basic security vulnerabilities and hardcoded secrets."""
    
    SECRET_KEYWORDS = ['api_key', 'secret', 'password', 'token', 'access_key', 'private_key']
    
    def analyze(self, code: str, tree: ast.AST, result: AnalysisResult):
        self._check_hardcoded_secrets(tree, result)
        self._check_unsafe_calls(tree, result)
        self._check_regex_injection(tree, result)

    def _check_hardcoded_secrets(self, tree: ast.AST, result: AnalysisResult):
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        name_lower = target.id.lower()
                        if any(key in name_lower for key in self.SECRET_KEYWORDS):
                            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                                val = node.value.value
                                if len(val) > 5: # Avoid false positives for empty or short strings
                                    result.issues.append(Issue(
                                        line=node.lineno,
                                        column=node.col_offset,
                                        type="Security",
                                        message=f"Potential hardcoded secret found in variable '{target.id}'",
                                        category="Security"
                                    ))

    def _check_unsafe_calls(self, tree: ast.AST, result: AnalysisResult):
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id == 'eval':
                        result.issues.append(Issue(
                            line=node.lineno,
                            column=node.col_offset,
                            type="Security",
                            message="Use of 'eval()' is highly discouraged as it can lead to code injection",
                            category="Security"
                        ))
                    elif node.func.id == 'exec':
                        result.issues.append(Issue(
                            line=node.lineno,
                            column=node.col_offset,
                            type="Security",
                            message="Use of 'exec()' is dangerous and can lead to remote code execution",
                            category="Security"
                        ))

    def _check_regex_injection(self, tree: ast.AST, result: AnalysisResult):
        # Basic check for unescaped input in regex (simplified)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in ('search', 'match', 'findall') and getattr(node.func.value, 'id', '') == 're':
                    if len(node.args) > 0 and not isinstance(node.args[0], ast.Constant):
                        result.issues.append(Issue(
                            line=node.lineno,
                            column=node.col_offset,
                            type="Warning",
                            message="Potential regex injection: Dynamic input used in regex pattern",
                            category="Security"
                        ))
