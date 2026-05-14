import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont, QIcon

# Ensure src is in path for imports to work correctly when running from root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Global font setup
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # App-wide settings
    app.setApplicationName("AI Code Reviewer")
    app.setOrganizationName("AI-Code-Studio")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
