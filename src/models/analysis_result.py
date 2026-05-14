from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class Issue:
    line: int
    column: int
    type: str  # e.g., 'Warning', 'Error', 'Security', 'Convention'
    message: str
    code: Optional[str] = None  # The offending line of code
    category: str = "General"  # e.g., 'Style', 'Complexity', 'Security'

@dataclass
class AnalysisResult:
    file_path: str
    lines_of_code: int = 0
    cyclomatic_complexity: int = 0
    quality_score: float = 0.0
    issues: List[Issue] = field(default_factory=list)
    functions_count: int = 0
    classes_count: int = 0
    duplication_percentage: float = 0.0
    has_syntax_error: bool = False
    error_message: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_valid(self) -> bool:
        return not self.has_syntax_error
