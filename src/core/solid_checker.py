import ast
from typing import List
from src.models.analysis_result import AnalysisResult, Issue

class SOLIDChecker:
    """Checks for violations of SOLID principles."""
    
    def analyze(self, tree: ast.AST, result: AnalysisResult):
        self._check_srp(tree, result)
        self._check_lsp(tree, result)

    def _check_srp(self, tree: ast.AST, result: AnalysisResult):
        """Single Responsibility Principle: Check if classes/functions do too much."""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Heuristic: many methods might indicate multiple responsibilities
                methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                if len(methods) > 15:
                    result.issues.append(Issue(
                        line=node.lineno,
                        column=node.col_offset,
                        type="Warning",
                        message=f"Class '{node.name}' has {len(methods)} methods, possibly violating SRP",
                        category="SOLID"
                    ))
            
            if isinstance(node, ast.FunctionDef):
                # Heuristic: deep nesting or many branches
                depth = self._get_max_nesting(node)
                if depth > 4:
                    result.issues.append(Issue(
                        line=node.lineno,
                        column=node.col_offset,
                        type="Warning",
                        message=f"Function '{node.name}' has high nesting depth ({depth}), possibly violating SRP",
                        category="SOLID"
                    ))

    def _check_lsp(self, tree: ast.AST, result: AnalysisResult):
        """Liskov Substitution Principle: Basic check for empty overrides."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Check for 'pass' or 'NotImplementedError' in child methods (simplified)
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    # This might just be an abstract method, but if it's not decorated, flag it
                    is_abstract = any(
                        (isinstance(d, ast.Name) and d.id == 'abstractmethod') or
                        (isinstance(d, ast.Attribute) and d.attr == 'abstractmethod')
                        for d in node.decorator_list
                    )
                    if not is_abstract and node.name != '__init__':
                        result.issues.append(Issue(
                            line=node.lineno,
                            column=node.col_offset,
                            type="Info",
                            message=f"Method '{node.name}' is empty without abstract decorator",
                            category="SOLID"
                        ))

    def _get_max_nesting(self, node: ast.AST) -> int:
        max_depth = 0
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.With, ast.Try)):
                max_depth = max(max_depth, 1 + self._get_max_nesting(child))
            else:
                max_depth = max(max_depth, self._get_max_nesting(child))
        return max_depth
