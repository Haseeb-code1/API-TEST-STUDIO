import pytest
from src.core.code_parser import CodeParser

class TestCodeParser:
    @pytest.fixture
    def parser(self):
        return CodeParser()

    def test_analyze_simple_code(self, parser, sample_python_code):
        result = parser.analyze_code(sample_python_code)
        assert result.is_valid
        assert result.functions_count == 2 # calculate_sum and __init__
        assert result.classes_count == 1
        assert result.lines_of_code == 8 # Excludes comments and empty lines

    def test_complexity_calculation(self, parser, complex_code):
        result = parser.analyze_code(complex_code)
        # 1 (base) + 1 (for) + 1 (if) + 1 (for) + 1 (elif) = 5
        assert result.cyclomatic_complexity == 5

    def test_syntax_error_detection(self, parser):
        bad_code = "def invalid_syntax(:"
        result = parser.analyze_code(bad_code)
        assert result.has_syntax_error
        assert "Syntax Error" in result.error_message
        assert len(result.issues) > 0

    def test_naming_convention_violation(self, parser):
        bad_naming = "def CamelCaseFunction(): pass"
        result = parser.analyze_code(bad_naming)
        assert any("snake_case" in issue.message for issue in result.issues)

    def test_class_naming_violation(self, parser):
        bad_class = "class low_case_class: pass"
        result = parser.analyze_code(bad_class)
        assert any("PascalCase" in issue.message for issue in result.issues)
