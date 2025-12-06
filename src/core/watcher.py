import logging
import time
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import QObject, pyqtSignal
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from watchdog.observers import Observer

logger = logging.getLogger(__name__)

class FileEventHandler(FileSystemEventHandler):
    """Handles file system events and triggers the callback."""
    
    def __init__(self, callback, extensions: list[str]):
        self.callback = callback
        self.extensions = [ext.lower() for ext in extensions]
        self.last_event_time = 0
        self.debounce_seconds = 1.0

    def on_created(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return

        path = Path(event.src_path)
        if path.suffix.lower() not in self.extensions:
            return

        # Debounce
        current_time = time.time()
        if current_time - self.last_event_time < self.debounce_seconds:
            return
        
        self.last_event_time = current_time
        logger.info(f"New file detected: {path}")
        self.callback(str(path))

class FileWatcher(QObject):
    """
    Watches a directory for new files and emits a signal when detected.
    Inherits from QObject to integrate with PyQt6.
    """
    file_detected = pyqtSignal(str)

    def __init__(self, target_dir: str):
        super().__init__()
        self.target_dir = Path(target_dir)
        self.observer: Optional[Observer] = None
        self.extensions = ['.pdf', '.jpg', '.jpeg', '.png']
        
        # Create directory if it doesn't exist
        if not self.target_dir.exists():
            self.target_dir.mkdir(parents=True, exist_ok=True)

    def start(self):
        """Starts the file watcher."""
        if self.observer is not None:
            return

        self.event_handler = FileEventHandler(self._on_file_created, self.extensions)
        self.observer = Observer()
        self.observer.schedule(self.event_handler, str(self.target_dir), recursive=False)
        self.observer.start()
        logger.info(f"File Watcher started on {self.target_dir}")

    def stop(self):
        """Stops the file watcher."""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None
            logger.info("File Watcher stopped")

    def _on_file_created(self, file_path: str):
        """Callback from watchdog thread. Emits signal (thread-safe in PyQt)."""
        self.file_detected.emit(file_path)
