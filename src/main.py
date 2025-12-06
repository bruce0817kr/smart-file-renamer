import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel
from src.utils.logger import setup_logger

logger = setup_logger("SmartFileRenamer")

def main():
    """Main entry point for the application."""
    logger.info("Application starting...")
    
    app = QApplication(sys.argv)
    
from src.gui.main_window import MainWindow

def main():
    """Main entry point for the application."""
    logger.info("Application starting...")
    
    app = QApplication(sys.argv)
    
    window = MainWindow()
    window.show()
    
    logger.info("Main window displayed")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
