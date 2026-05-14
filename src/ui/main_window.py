import sys
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QFileDialog, QFrame, 
    QTextEdit, QSplitter, QScrollArea, QStackedWidget
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QSize
from PyQt6.QtGui import QIcon, QFont

from src.core.code_parser import CodeParser, AnalysisObserver
from src.models.analysis_result import AnalysisResult
from src.database.db_manager import DBManager
from src.ui.history_dialog import HistoryDialog
from src.core.ai_engine import AIEngine
from src.core.report_generator import ReportGenerator

class MainWindow(QMainWindow, AnalysisObserver):
    def __init__(self):
        super().__init__()
        self.parser = CodeParser()
        self.db_manager = DBManager()
        self.ai_engine = AIEngine()
        self.report_generator = ReportGenerator()
        self.last_result = None
        
        self.parser.attach(self)
        # Add a lambda observer for DB saving
        self.parser.attach(type('DBObserver', (AnalysisObserver,), 
            {'on_analysis_complete': lambda s, r: self.db_manager.save_analysis(r)})())
            
        self.current_theme = "dark"
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("AI Code Reviewer - Professional Edition")
        self.resize(1200, 800)
        
        # Load theme
        self.load_stylesheet()
        
        # Central Widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Sidebar
        self.setup_sidebar()
        
        # Content Area
        self.setup_content_area()
        
    def load_stylesheet(self):
        theme_file = "dark_theme.qss" if self.current_theme == "dark" else "light_theme.qss"
        style_path = os.path.join(os.path.dirname(__file__), "..", "resources", "styles", theme_file)
        if os.path.exists(style_path):
            with open(style_path, "r") as f:
                self.setStyleSheet(f.read())

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.load_stylesheet()

    def setup_sidebar(self):
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(250)
        
        layout = QVBoxLayout(self.sidebar)
        layout.setContentsMargins(20, 40, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel("AI REVIEWER")
        title.setObjectName("Title")
        layout.addWidget(title)
        
        self.btn_upload = QPushButton("Upload Code")
        self.btn_upload.setObjectName("PrimaryButton")
        self.btn_upload.clicked.connect(self.upload_file)
        layout.addWidget(self.btn_upload)
        
        self.btn_analyze = QPushButton("Run Analysis")
        self.btn_analyze.clicked.connect(self.run_analysis)
        layout.addWidget(self.btn_analyze)
        
        self.btn_history = QPushButton("View History")
        self.btn_history.clicked.connect(self.show_history)
        layout.addWidget(self.btn_history)
        
        self.btn_export = QPushButton("Export Report")
        self.btn_export.clicked.connect(self.export_report)
        layout.addWidget(self.btn_export)
        
        self.btn_ai_explain = QPushButton("AI Explain")
        self.btn_ai_explain.setObjectName("PrimaryButton")
        self.btn_ai_explain.clicked.connect(self.ai_explain)
        layout.addWidget(self.btn_ai_explain)
        
        layout.addStretch()
        
        self.btn_theme = QPushButton("Switch Theme")
        self.btn_theme.clicked.connect(self.toggle_theme)
        layout.addWidget(self.btn_theme)
        
        self.btn_settings = QPushButton("Settings")
        layout.addWidget(self.btn_settings)
        
        self.main_layout.addWidget(self.sidebar)

    def setup_content_area(self):
        self.content_widget = QWidget()
        layout = QVBoxLayout(self.content_widget)
        layout.setContentsMargins(30, 40, 30, 30)
        
        self.splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Code Viewer
        self.code_editor = QTextEdit()
        self.code_editor.setPlaceholderText("Upload or paste Python code here...")
        self.splitter.addWidget(self.code_editor)
        
        # Analysis Dashboard
        self.dashboard = QWidget()
        dash_layout = QVBoxLayout(self.dashboard)
        
        self.stats_row = QHBoxLayout()
        self.score_card = self.create_stat_card("Quality Score", "N/A")
        self.loc_card = self.create_stat_card("LOC", "0")
        self.complexity_card = self.create_stat_card("Complexity", "0")
        self.volume_card = self.create_stat_card("Volume", "0")
        
        self.stats_row.addWidget(self.score_card)
        self.stats_row.addWidget(self.loc_card)
        self.stats_row.addWidget(self.complexity_card)
        self.stats_row.addWidget(self.volume_card)
        
        dash_layout.addLayout(self.stats_row)
        
        self.results_area = QTextEdit()
        self.results_area.setReadOnly(True)
        self.results_area.setPlaceholderText("Analysis results will appear here...")
        dash_layout.addWidget(self.results_area)
        
        self.splitter.addWidget(self.dashboard)
        
        layout.addWidget(self.splitter)
        self.main_layout.addWidget(self.content_widget)

    def create_stat_card(self, label, value):
        card = QFrame()
        card.setStyleSheet("background-color: #181825; border-radius: 10px; border: 1px solid #313244;")
        layout = QVBoxLayout(card)
        
        val_label = QLabel(value)
        val_label.setObjectName("StatsValue")
        val_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        name_label = QLabel(label)
        name_label.setObjectName("StatsLabel")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(val_label)
        layout.addWidget(name_label)
        
        card.value_label = val_label # Store reference
        return card

    def upload_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Python File", "", "Python Files (*.py)")
        if file_path:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.code_editor.setPlainText(f.read())
            self.statusBar().showMessage(f"Loaded: {os.path.basename(file_path)}")

    def run_analysis(self):
        code = self.code_editor.toPlainText()
        if not code.strip():
            self.results_area.setPlainText("Please enter or upload code first.")
            return
            
        # Analysis results will come back via on_analysis_complete
        self.parser.analyze_code(code)

    def show_history(self):
        history = self.db_manager.get_history()
        dialog = HistoryDialog(history, self)
        dialog.exec()

    def on_analysis_complete(self, result: AnalysisResult):
        self.last_result = result
        self.update_ui_with_results(result)

    def ai_explain(self):
        if not self.last_result or not self.last_result.issues:
            self.results_area.setHtml("<b style='color: #f9e2af;'>No issues to explain.</b>")
            return
            
        self.results_area.setHtml("<i style='color: #89b4fa;'>Consulting Local AI (Phi-3 Mini)...</i>")
        QApplication.processEvents() # Update UI
        
        # Explain the first issue for demo purposes
        first_issue = self.last_result.issues[0]
        explanation = self.ai_engine.explain_issue(first_issue.message, first_issue.code)
        
        report = self.results_area.toHtml()
        report += f"<div style='background-color: #313244; padding: 10px; border-radius: 5px; margin-top: 10px;'>"
        report += f"<h3 style='color: #89b4fa;'>🤖 AI Explanation:</h3>"
        report += f"<p>{explanation}</p></div>"
        self.results_area.setHtml(report)

    def export_report(self):
        if not self.last_result:
            return
            
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Report", "report.md", "Markdown Files (*.md);;JSON Files (*.json)")
        if file_path:
            if file_path.endswith('.json'):
                self.report_generator.generate_json(self.last_result, file_path)
            else:
                self.report_generator.generate_markdown(self.last_result, file_path)
            self.statusBar().showMessage(f"Report saved to: {os.path.basename(file_path)}")

    def update_ui_with_results(self, result: AnalysisResult):
        # Update cards
        self.score_card.value_label.setText(f"{result.quality_score:.1f}")
        self.loc_card.value_label.setText(str(result.lines_of_code))
        self.complexity_card.value_label.setText(str(result.cyclomatic_complexity))
        
        halstead = result.metrics.get('halstead', {})
        self.volume_card.value_label.setText(str(halstead.get('volume', 0)))
        
        # Update results text
        if result.has_syntax_error:
            self.results_area.setHtml(f"<b style='color: #f38ba8;'>Syntax Error:</b> {result.error_message}")
            return
            
        report = "<h2>Analysis Report</h2>"
        
        # 1. Advanced Metrics Section
        report += "<h3>Advanced Metrics</h3>"
        report += f"<p><b>Halstead Effort:</b> {halstead.get('effort', 0)}</p>"
        report += f"<p><b>Est. Time to Implement:</b> {halstead.get('time', 0)}s</p>"
        
        deps = result.metrics.get('dependencies', [])
        if deps:
            report += f"<p><b>Dependencies:</b> {', '.join(deps)}</p>"
            
        # 2. Issues Section
        if not result.issues:
            report += "<h3 style='color: #a6e3a1;'>✅ No issues found!</h3>"
        else:
            report += f"<h3>Issues Found ({len(result.issues)})</h3>"
            
            # Group issues by category
            categories = {}
            for issue in result.issues:
                cat = issue.category
                if cat not in categories: categories[cat] = []
                categories[cat].append(issue)
            
            for cat, items in categories.items():
                report += f"<h4>{cat}</h4><ul>"
                for issue in items:
                    color = "#fab387" if issue.type == "Warning" else "#f38ba8" if issue.type == "Error" else "#89b4fa"
                    report += f"<li><b style='color: {color};'>[{issue.type}]</b> (Line {issue.line}): {issue.message}</li>"
                report += "</ul>"
        
        self.results_area.setHtml(report)
