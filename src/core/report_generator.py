import json
import os
from datetime import datetime
from typing import List, Dict, Any
from src.models.analysis_result import AnalysisResult

class ReportGenerator:
    """Generates analysis reports in various formats."""
    
    def generate_json(self, result: AnalysisResult, output_path: str):
        data = {
            "summary": {
                "file": result.file_path,
                "timestamp": datetime.now().isoformat(),
                "quality_score": result.quality_score,
                "lines_of_code": result.lines_of_code,
                "complexity": result.cyclomatic_complexity,
                "issues_count": len(result.issues)
            },
            "metrics": {
                "functions": result.functions_count,
                "classes": result.classes_count,
                "duplication": result.duplication_percentage
            },
            "issues": [
                {
                    "line": i.line,
                    "column": i.column,
                    "type": i.type,
                    "category": i.category,
                    "message": i.message,
                    "code": i.code
                } for i in result.issues
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)

    def generate_markdown(self, result: AnalysisResult, output_path: str):
        md = f"# AI Code Review Report\n\n"
        md += f"**File:** `{result.file_path}`  \n"
        md += f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n"
        md += f"**Quality Score:** `{result.quality_score:.1f}/100`  \n\n"
        
        md += "## Metrics Summary\n"
        md += f"- **Lines of Code:** {result.lines_of_code}\n"
        md += f"- **Cyclomatic Complexity:** {result.cyclomatic_complexity}\n"
        md += f"- **Functions:** {result.functions_count}\n"
        md += f"- **Classes:** {result.classes_count}\n\n"
        
        md += "## Issues Found\n"
        if not result.issues:
            md += "✅ No issues found! Excellent code quality.\n"
        else:
            md += "| Line | Type | Category | Message |\n"
            md += "|------|------|----------|---------|\n"
            for i in result.issues:
                md += f"| {i.line} | {i.type} | {i.category} | {i.message} |\n"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md)
