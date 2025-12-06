import logging
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QListWidget, QPushButton, QLabel, QStatusBar, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSlot, QThread, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent

from src.core.watcher import FileWatcher
from src.core.processor import DocumentProcessor
from src.core.learner import FeedbackManager

logger = logging.getLogger(__name__)

class RenameWorker(QThread):
    """Background worker for processing files to avoid freezing UI."""
    finished = pyqtSignal(str, str, str) # original_path, new_name, error_msg

    def __init__(self, processor, file_path):
        super().__init__()
        self.processor = processor
        self.file_path = file_path

    def run(self):
        try:
            new_name_with_ext = self.processor.process_file(self.file_path)
            if new_name_with_ext:
                self.finished.emit(self.file_path, new_name_with_ext, "")
            else:
                self.finished.emit(self.file_path, "", "AI returned no name")
        except Exception as e:
            self.finished.emit(self.file_path, "", str(e))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart File Renamer")
        self.setGeometry(100, 100, 800, 600)
        self.setAcceptDrops(True)  # Enable Drag & Drop
        
        # Core Components
        self.target_dir = Path("./input")
        self.watcher = FileWatcher(str(self.target_dir))
        self.processor = DocumentProcessor()
        self.learner = FeedbackManager() # Collective Learning
        
        # History for Undo
        self.history = []  # List of tuples: (new_path, old_path, original_name)
        
        # Keep track of active workers to prevent GC
        self.active_workers = {} 

        self._init_ui()
        self._connect_signals()
        
        # Start Watcher by default
        self.watcher.start()
        self.status_bar.showMessage(f"Monitoring: {self.target_dir.absolute()}")

    def _init_ui(self):
        """Initialize user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        # Header / Status
        self.header_label = QLabel("Drag files here or drop them in the input folder")
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #555;")
        layout.addWidget(self.header_label)

        # File List
        self.file_list = QListWidget()
        layout.addWidget(self.file_list)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.undo_btn = QPushButton("Undo Last Rename")
        self.undo_btn.clicked.connect(self.undo_last_action)
        self.undo_btn.setEnabled(False)
        btn_layout.addWidget(self.undo_btn)
        
        self.toggle_btn = QPushButton("Stop Monitoring")
        self.toggle_btn.clicked.connect(self.toggle_monitoring)
        btn_layout.addWidget(self.toggle_btn)
        
        layout.addLayout(btn_layout)
        
        # Status Bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    def _connect_signals(self):
        """Connect core signals to UI slots."""
        self.watcher.file_detected.connect(self.handle_new_file)

    # --- Drag & Drop ---
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        for f in files:
            self.process_file_async(f)

    # --- Logic ---
    @pyqtSlot(str)
    def handle_new_file(self, file_path: str):
        """Slot for FileWatcher signal."""
        logger.info(f"UI detected new file: {file_path}")
        self.process_file_async(file_path)

    def process_file_async(self, file_path: str):
        """Starts a background worker to process the file."""
        self.status_bar.showMessage(f"AI Processing: {file_path}...")
        self.header_label.setText(f"🤖 AI is thinking about a name for {Path(file_path).name}...")
        
        worker = RenameWorker(self.processor, file_path)
        worker.finished.connect(self._on_process_finished)
        
        # Store worker to prevent garbage collection
        self.active_workers[file_path] = worker 
        worker.start()

    @pyqtSlot(str, str, str)
    def _on_process_finished(self, old_path_str, new_name, error_msg):
        """Callback when worker finishes."""
        # Cleanup worker
        if old_path_str in self.active_workers:
            del self.active_workers[old_path_str]
            
        self.header_label.setText("Drag files here or drop them in the input folder")
            
        if error_msg or not new_name:
            logger.error(f"Processing failed: {error_msg}")
            self.status_bar.showMessage(f"Failed: {Path(old_path_str).name}")
            self.file_list.addItem(f"❌ Failed: {Path(old_path_str).name} ({error_msg})")
            return

        self.rename_file(old_path_str, new_name)

    def rename_file(self, old_path_str: str, new_name: str):
        """Renames the file and updates history."""
        old_path = Path(old_path_str)
        new_path = old_path.parent / new_name
        
        try:
            # Check if exists
            if new_path.exists():
                count = 1
                while new_path.exists():
                    new_path = old_path.parent / f"{new_path.stem}_{count}{new_path.suffix}"
                    count += 1
            
            old_path.rename(new_path)
            
            # Update UI
            log_msg = f"✅ {old_path.name} -> {new_path.name}"
            self.file_list.addItem(log_msg)
            self.status_bar.showMessage(f"Success! Renamed to: {new_path.name}")
            
            # Learner Log
            self.learner.log_feedback(old_path.name, new_name, action="auto_rename")
            
            # Update History
            self.history.append((new_path, old_path, old_path.name))
            self.undo_btn.setEnabled(True)
            
        except OSError as e:
            logger.error(f"Rename failed: {e}")
            self.status_bar.showMessage(f"Rename Error: {e}")

    def undo_last_action(self):
        """Reverts the last rename."""
        if not self.history:
            return
            
        new_path, old_path, original_name_str = self.history.pop()
        
        try:
            if new_path.exists():
                new_path.rename(old_path)
                self.file_list.addItem(f"↩️ Undo: {new_path.name} -> {old_path.name}")
                self.status_bar.showMessage(f"Reverted: {old_path.name}")
                
                # Learner Log (Negative Feedback)
                self.learner.log_feedback(
                    original_name=original_name_str,
                    ai_suggestion=new_path.name,
                    action="undo"
                )
            else:
                self.status_bar.showMessage("File missing, cannot undo.")
        except OSError as e:
             self.status_bar.showMessage(f"Undo Failed: {e}")
        
        if not self.history:
            self.undo_btn.setEnabled(False)

    def toggle_monitoring(self):
        if self.toggle_btn.text() == "Stop Monitoring":
            self.watcher.stop()
            self.toggle_btn.setText("Start Monitoring")
            self.status_bar.showMessage("Monitoring Stopped")
        else:
            self.watcher.start()
            self.toggle_btn.setText("Stop Monitoring")
            self.status_bar.showMessage(f"Monitoring: {self.target_dir.absolute()}")

    def closeEvent(self, event):
        self.watcher.stop()
        event.accept()
