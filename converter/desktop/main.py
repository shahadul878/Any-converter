"""
Main entry point for the desktop application.
"""

import sys
from PySide6.QtWidgets import QApplication
from .main_window import MainWindow


def main():
    """Main function to start the desktop application."""
    app = QApplication(sys.argv)
    app.setApplicationName("Convert Any")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Convert Any Team")
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Start event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
