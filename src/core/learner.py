import json
import logging
import datetime
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class FeedbackManager:
    """
    Manages local collection of user feedback for Collective Learning.
    Stores data in a JSONL (JSON Lines) file.
    """
    
    def __init__(self, data_file: str = "learning_data.jsonl"):
        self.data_file = Path(data_file)
        
    def log_feedback(self, 
                    original_name: str, 
                    ai_suggestion: str, 
                    final_name: Optional[str] = None, 
                    action: str = "auto_rename",
                    text_snippet: str = ""):
        """
        Logs a feedback event.
        
        Args:
            original_name: The original filename.
            ai_suggestion: The filename suggested by AI.
            final_name: The actual filename after user action (if different).
            action: Type of action ('auto_rename', 'undo', 'user_correction').
            text_snippet: First few chars of the document for context (optional).
        """
        
        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "original_name": original_name,
            "ai_suggestion": ai_suggestion,
            "final_name": final_name or ai_suggestion,
            "action": action,
            "text_snippet_hash": hash(text_snippet) if text_snippet else None
        }
        
        try:
            with open(self.data_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            logger.info(f"Feedback logged: {action}")
        except Exception as e:
            logger.error(f"Failed to log feedback: {e}")

    def get_stats(self) -> Dict[str, int]:
        """Returns simple stats about collected data."""
        stats = {"total_events": 0, "undo_count": 0}
        if not self.data_file.exists():
            return stats
            
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                for line in f:
                    data = json.loads(line)
                    stats["total_events"] += 1
                    if data.get("action") == "undo":
                        stats["undo_count"] += 1
        except Exception:
            pass
        return stats
