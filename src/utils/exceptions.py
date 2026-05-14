class AIReviewerException(Exception):
    """Base exception for the AI Code Reviewer application."""
    pass

class AIException(AIReviewerException):
    """Exception raised when there is an error with the AI engine."""
    pass

class AnalysisException(AIReviewerException):
    """Exception raised when there is an error during code analysis."""
    pass

class DatabaseException(AIReviewerException):
    """Exception raised when there is an error with the database."""
    pass
