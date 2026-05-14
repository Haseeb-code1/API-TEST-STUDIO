import ast
from typing import List, Dict, Set
from src.models.analysis_result import AnalysisResult, Issue

class CloneDetector:
    """Detects duplicated code blocks (clones) within a file."""
    
    def analyze(self, code: str, result: AnalysisResult):
        lines = [line.strip() for line in code.splitlines() if line.strip()]
        if len(lines) < 20: # Skip very small files
            return
            
        duplicates = self._find_duplicates(lines)
        if duplicates:
            result.duplication_percentage = (len(duplicates) * 3 / len(lines)) * 100
            for line_no in duplicates:
                result.issues.append(Issue(
                    line=line_no,
                    column=0,
                    type="Warning",
                    message="Detected duplicated code block",
                    category="Duplication"
                ))

    def _find_duplicates(self, lines: List[str]) -> Set[int]:
        # Simple sliding window duplication check (3 lines min)
        window_size = 3
        seen: Dict[str, int] = {}
        duplicates: Set[int] = set()
        
        for i in range(len(lines) - window_size + 1):
            window = "\n".join(lines[i:i+window_size])
            if window in seen:
                duplicates.add(i + 1)
            else:
                seen[window] = i + 1
        
        return duplicates
