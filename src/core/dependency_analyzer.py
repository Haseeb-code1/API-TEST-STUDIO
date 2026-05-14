import ast
from typing import List, Set, Dict
from src.models.analysis_result import AnalysisResult

class DependencyAnalyzer:
    """Analyzes code dependencies by tracking imports."""
    
    def analyze(self, tree: ast.AST, result: AnalysisResult):
        imports = self._extract_imports(tree)
        result.metrics['dependencies'] = imports

    def _extract_imports(self, tree: ast.AST) -> List[str]:
        dependencies = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    dependencies.add(alias.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    dependencies.add(node.module.split('.')[0])
        
        return sorted(list(dependencies))
