# AI Code Reviewer - Professional Desktop Application

## Project Overview
AI Code Reviewer is a production-grade desktop application for analyzing code quality, detecting issues, and suggesting improvements using local AI (Phi-3 Mini). It features a modern GUI with smooth animations and follows professional software development best practices.

## Technology Stack
- **Frontend**: PyQt6 (6.6+), QPropertyAnimation
- **Backend**: Python 3.10+, AST (Abstract Syntax Tree)
- **AI**: Ollama + Phi-3 Mini (Local AI)
- **Code Analysis**: pylint, flake8, bandit, custom analyzers
- **Testing**: pytest, pytest-cov
- **DevOps**: GitHub Actions, PyInstaller
- **Database**: SQLite3

## Features
- **Code Quality Analysis**: In-depth analysis of Python code using AST and linting tools.
- **AI Integration**: Local AI (Phi-3) for explaining issues and suggesting refactoring.
- **Design Pattern Detection**: Identify common design patterns (Singleton, Factory, etc.).
- **Security Scanning**: Detect hardcoded secrets and common vulnerabilities.
- **Modern GUI**: Smooth animations, dark/light themes, and responsive layout.
- **Comprehensive Reporting**: Generate PDF/JSON/HTML reports.

## Getting Started

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/) (installed and running)
- Phi-3 Mini model (`ollama pull phi3:mini`)

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/Haseeb-code1/API-TEST-STUDIO.git
   cd API-TEST-STUDIO
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the App
```bash
python src/main.py
```

## Agile Methodology
This project follows Scrum with 2-week sprints over 12 weeks.
- **Phase 1 (Sprint 1-2)**: MVP - Core code analysis and UI.
- **Phase 2 (Sprint 3-4)**: AI integration and advanced metrics.
- **Phase 3 (Sprint 5-6)**: Enterprise features and optimization.

## Testing
Run the test suite:
```bash
pytest
```
Target coverage: 85%+

## License
MIT License
