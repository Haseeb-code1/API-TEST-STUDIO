import ast
import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from src.models.analysis_result import AnalysisResult, Issue
from src.core.pattern_analyzer import PatternAnalyzer
from src.core.security_analyzer import SecurityAnalyzer
from src.core.solid_checker import SOLIDChecker
from src.core.metrics_analyzer import MetricsAnalyzer
from src.core.dependency_analyzer import DependencyAnalyzer
from src.core.clone_detector import CloneDetector

class AnalysisObserver:
    def on_analysis_complete(self, result: AnalysisResult):
        raise NotImplementedError("Observers must implement on_analysis_complete")

class CodeParser:
    """Parses Python code using AST to extract metrics and basic issues."""
    
    def __init__(self):
        self.pattern_analyzer = PatternAnalyzer()
        self.security_analyzer = SecurityAnalyzer()
        self.solid_checker = SOLIDChecker()
        self.metrics_analyzer = MetricsAnalyzer()
        self.dependency_analyzer = DependencyAnalyzer()
        self.clone_detector = CloneDetector()
        self._observers: List[AnalysisObserver] = []

    def attach(self, observer: AnalysisObserver):
        self._observers.append(observer)

    def notify(self, result: AnalysisResult):
        for observer in self._observers:
            observer.on_analysis_complete(result)
    
    def analyze_file(self, file_path: str) -> AnalysisResult:
        if not os.path.exists(file_path):
            return AnalysisResult(file_path=file_path, has_syntax_error=True, error_message="File not found")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return self.analyze_code(content, file_path)
        except Exception as e:
            return AnalysisResult(file_path=file_path, has_syntax_error=True, error_message=str(e))

    def analyze_code(self, code: str, file_path: str = "memory") -> AnalysisResult:
        result = AnalysisResult(file_path=file_path)
        result.lines_of_code = len([line for line in code.splitlines() if line.strip() and not line.strip().startswith('#')])
        
        try:
            tree = ast.parse(code)
            
            # Metrics collection
            func_defs = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            class_defs = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
            
            result.functions_count = len(func_defs)
            result.classes_count = len(class_defs)
            
            # Simple complexity (nodes that branch)
            complexity = 1
            for node in ast.walk(tree):
                if isinstance(node, (ast.If, ast.While, ast.For, ast.And, ast.Or, ast.ExceptHandler)):
                    complexity += 1
            result.cyclomatic_complexity = complexity
            
            # Pattern Detection
            self.pattern_analyzer.analyze(tree, result)
            
            # Security Analysis
            self.security_analyzer.analyze(code, tree, result)
            
            # SOLID Principles Check
            self.solid_checker.analyze(tree, result)
            
            # Advanced Metrics (Halstead, etc.)
            self.metrics_analyzer.analyze(code, tree, result)
            
            # Dependency Analysis
            self.dependency_analyzer.analyze(tree, result)
            
            # Code Clone Detection
            self.clone_detector.analyze(code, result)
            
            # Basic convention checking
            self._check_conventions(tree, result, code.splitlines())
            
            # Calculate quality score (simple formula)
            base_score = 100.0
            penalty = len(result.issues) * 5
            if complexity > 10:
                penalty += (complexity - 10) * 2
            
            result.quality_score = max(0.0, base_score - penalty)
            
        except SyntaxError as e:
            result.has_syntax_error = True
            result.error_message = f"Syntax Error at line {e.lineno}: {e.msg}"
            result.issues.append(Issue(
                line=e.lineno or 0,
                column=e.offset or 0,
                type="Error",
                message=f"Syntax Error: {e.msg}",
                category="Syntax"
            ))

        self.notify(result)
        return result

    def _check_conventions(self, tree: ast.AST, result: AnalysisResult, lines: List[str]):
        """Basic naming convention and length checks."""
        for node in ast.walk(tree):
            # Function name check (snake_case)
            if isinstance(node, ast.FunctionDef):
                if not node.name.islower() and '_' not in node.name:
                    # Simple heuristic: if not all lower and no underscore, maybe it's CamelCase
                    if any(c.isupper() for c in node.name):
                        result.issues.append(Issue(
                            line=node.lineno,
                            column=node.col_offset,
                            type="Convention",
                            message=f"Function name '{node.name}' should use snake_case",
                            category="Style",
                            code=lines[node.lineno-1].strip() if node.lineno <= len(lines) else None
                        ))
                
                # Check function length
                func_lines = node.end_lineno - node.lineno if hasattr(node, 'end_lineno') else 0
                if func_lines > 50:
                    result.issues.append(Issue(
                        line=node.lineno,
                        column=node.col_offset,
                        type="Warning",
                        message=f"Function '{node.name}' is too long ({func_lines} lines)",
                        category="Complexity",
                        code=lines[node.lineno-1].strip() if node.lineno <= len(lines) else None
                    ))

            # Class name check (PascalCase)
            if isinstance(node, ast.ClassDef):
                if not node.name[0].isupper():
                    result.issues.append(Issue(
                        line=node.lineno,
                        column=node.col_offset,
                        type="Convention",
                        message=f"Class name '{node.name}' should use PascalCase",
                        category="Style",
                        code=lines[node.lineno-1].strip() if node.lineno <= len(lines) else None
                    ))
