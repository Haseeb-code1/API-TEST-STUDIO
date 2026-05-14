import ast
import math
from typing import Dict, Set, List
from src.models.analysis_result import AnalysisResult

class MetricsAnalyzer:
    """Calculates advanced software metrics like Halstead."""
    
    def analyze(self, code: str, tree: ast.AST, result: AnalysisResult):
        halstead = self._calculate_halstead(tree)
        # We can extend AnalysisResult or just log these for now.
        # Since the spec asks for "Advanced Code Metrics", let's assume we want to store them.
        result.metrics = getattr(result, 'metrics', {})
        result.metrics['halstead'] = halstead

    def _calculate_halstead(self, tree: ast.AST) -> Dict[str, float]:
        operators: List[str] = []
        operands: List[str] = []
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow, 
                               ast.LShift, ast.RShift, ast.BitOr, ast.BitXor, ast.BitAnd, 
                               ast.FloorDiv, ast.And, ast.Or, ast.Not, ast.Invert, 
                               ast.UAdd, ast.USub, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, 
                               ast.Gt, ast.GtE, ast.Is, ast.IsNot, ast.In, ast.NotIn)):
                operators.append(type(node).__name__)
            
            elif isinstance(node, (ast.Name, ast.Constant)):
                if isinstance(node, ast.Name):
                    operands.append(node.id)
                else:
                    operands.append(str(node.value))
            
            elif isinstance(node, (ast.If, ast.While, ast.For, ast.With, ast.Try, ast.Call)):
                operators.append(type(node).__name__)

        n1 = len(set(operators)) # unique operators
        n2 = len(set(operands))  # unique operands
        N1 = len(operators)      # total operators
        N2 = len(operands)       # total operands
        
        vocabulary = n1 + n2
        length = N1 + N2
        
        if vocabulary == 0:
            return {"volume": 0, "difficulty": 0, "effort": 0}
            
        volume = length * math.log2(vocabulary)
        difficulty = (n1 / 2) * (N2 / n2) if n2 > 0 else 0
        effort = difficulty * volume
        
        return {
            "vocabulary": vocabulary,
            "length": length,
            "volume": round(volume, 2),
            "difficulty": round(difficulty, 2),
            "effort": round(effort, 2),
            "time": round(effort / 18, 2) # time in seconds to implement
        }
