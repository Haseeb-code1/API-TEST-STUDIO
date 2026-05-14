import ast
from typing import List
from src.models.analysis_result import AnalysisResult, Issue

class PatternAnalyzer:
    """Detects design patterns in Python code."""
    
    def analyze(self, tree: ast.AST, result: AnalysisResult):
        self._detect_singleton(tree, result)
        self._detect_factory(tree, result)

    def _detect_singleton(self, tree: ast.AST, result: AnalysisResult):
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Check for __new__ or a class attribute holding the instance
                has_instance_attr = any(
                    isinstance(stmt, ast.Assign) and 
                    any(isinstance(t, ast.Name) and t.id in ('_instance', 'instance') for t in stmt.targets)
                    for stmt in node.body
                )
                has_get_instance = any(
                    isinstance(stmt, ast.FunctionDef) and stmt.name in ('get_instance', 'getInstance')
                    for stmt in node.body
                )
                
                if has_instance_attr or has_get_instance:
                    result.issues.append(Issue(
                        line=node.lineno,
                        column=node.col_offset,
                        type="Info",
                        message=f"Detected potential Singleton pattern in class '{node.name}'",
                        category="DesignPattern"
                    ))

    def _detect_factory(self, tree: ast.AST, result: AnalysisResult):
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and ('create' in node.name.lower() or 'factory' in node.name.lower()):
                # Check if it returns different types based on input (simplified)
                returns_class = any(
                    isinstance(n, ast.Return) and isinstance(n.value, ast.Call)
                    for n in ast.walk(node)
                )
                if returns_class:
                    result.issues.append(Issue(
                        line=node.lineno,
                        column=node.col_offset,
                        type="Info",
                        message=f"Detected potential Factory pattern in function '{node.name}'",
                        category="DesignPattern"
                    ))
