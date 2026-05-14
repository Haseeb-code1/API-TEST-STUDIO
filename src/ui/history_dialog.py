from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt

class HistoryDialog(QDialog):
    def __init__(self, history_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Analysis History")
        self.resize(800, 500)
        self.setStyleSheet("""
            QDialog { background-color: #1e1e2e; color: #cdd6f4; }
            QTableWidget { background-color: #11111b; border: 1px solid #313244; color: #cdd6f4; }
            QHeaderView::section { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; }
        """)
        
        layout = QVBoxLayout(self)
        
        self.table = QTableWidget(len(history_data), 5)
        self.table.setHorizontalHeaderLabels(["Date", "File", "Score", "LOC", "Complexity"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        for i, row in enumerate(history_data):
            self.table.setItem(i, 0, QTableWidgetItem(row['timestamp'].split('T')[0]))
            self.table.setItem(i, 1, QTableWidgetItem(row['file_path']))
            self.table.setItem(i, 2, QTableWidgetItem(f"{row['quality_score']:.1f}"))
            self.table.setItem(i, 3, QTableWidgetItem(str(row['loc'])))
            self.table.setItem(i, 4, QTableWidgetItem(str(row['complexity'])))
            
        layout.addWidget(self.table)
