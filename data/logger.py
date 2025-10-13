import json
import os
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
from pathlib import Path


class ChatLogger:
    """Handles logging of conversations, feedback, and system events"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Setup different log files
        self.chat_log_file = self.log_dir / "chat_history.jsonl"
        self.feedback_log_file = self.log_dir / "feedback.jsonl"
        self.system_log_file = self.log_dir / "system.log"
        
        # Setup system logger
        self.logger = logging.getLogger("LlamaChat")
        self.logger.setLevel(logging.INFO)
        
        # Create file handler if not exists
        if not self.logger.handlers:
            file_handler = logging.FileHandler(self.system_log_file)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        
        # Session tracking
        self.session_id = self._generate_session_id()
        self.session_start_time = time.time()
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"session_{timestamp}_{int(time.time() % 10000)}"
    
    def log_conversation(self, user_input: str, assistant_response: str, 
                        metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Log a conversation turn
        
        Args:
            user_input: User's message
            assistant_response: Assistant's response
            metadata: Additional metadata (model params, timing, etc.)
        """
        try:
            log_entry = {
                "session_id": self.session_id,
                "timestamp": time.time(),
                "datetime": datetime.now().isoformat(),
                "user_input": user_input,
                "assistant_response": assistant_response,
                "metadata": metadata or {}
            }
            
            self._append_to_jsonl(self.chat_log_file, log_entry)
            self.logger.info(f"Logged conversation turn for session {self.session_id}")
            
        except Exception as e:
            self.logger.error(f"Error logging conversation: {e}")
    
    def log_feedback(self, message_id: str, feedback_type: str, 
                    feedback_data: Dict[str, Any]) -> None:
        """
        Log user feedback
        
        Args:
            message_id: Unique identifier for the message being rated
            feedback_type: Type of feedback (rating, thumbs_up_down, etc.)
            feedback_data: Feedback content and details
        """
        try:
            feedback_entry = {
                "session_id": self.session_id,
                "message_id": message_id,
                "timestamp": time.time(),
                "datetime": datetime.now().isoformat(),
                "feedback_type": feedback_type,
                "feedback_data": feedback_data
            }
            
            self._append_to_jsonl(self.feedback_log_file, feedback_entry)
            self.logger.info(f"Logged feedback for message {message_id}")
            
        except Exception as e:
            self.logger.error(f"Error logging feedback: {e}")
    
    def log_system_event(self, event_type: str, event_data: Dict[str, Any]) -> None:
        """
        Log system events (model loading, errors, etc.)
        
        Args:
            event_type: Type of system event
            event_data: Event details
        """
        try:
            self.logger.info(f"{event_type}: {json.dumps(event_data)}")
            
        except Exception as e:
            self.logger.error(f"Error logging system event: {e}")
    
    def get_chat_history(self, session_id: Optional[str] = None, 
                        limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve chat history
        
        Args:
            session_id: Optional session ID to filter by
            limit: Maximum number of entries to return
            
        Returns:
            List of chat log entries
        """
        try:
            if not self.chat_log_file.exists():
                return []
            
            entries = []
            with open(self.chat_log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        
                        # Filter by session ID if specified
                        if session_id and entry.get("session_id") != session_id:
                            continue
                        
                        entries.append(entry)
                        
                        # Apply limit if specified
                        if limit and len(entries) >= limit:
                            break
                            
                    except json.JSONDecodeError:
                        continue
            
            # Return most recent entries first if limit is applied
            if limit:
                entries = entries[-limit:]
            
            return entries
            
        except Exception as e:
            self.logger.error(f"Error retrieving chat history: {e}")
            return []
    
    def get_session_stats(self, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get statistics for a session
        
        Args:
            session_id: Session ID (defaults to current session)
            
        Returns:
            Dictionary with session statistics
        """
        target_session = session_id or self.session_id
        chat_history = self.get_chat_history(session_id=target_session)
        
        if not chat_history:
            return {"error": "No chat history found for session"}
        
        # Calculate stats
        total_turns = len(chat_history)
        total_user_chars = sum(len(entry["user_input"]) for entry in chat_history)
        total_assistant_chars = sum(len(entry["assistant_response"]) for entry in chat_history)
        
        # Get time range
        start_time = min(entry["timestamp"] for entry in chat_history)
        end_time = max(entry["timestamp"] for entry in chat_history)
        duration_minutes = (end_time - start_time) / 60
        
        return {
            "session_id": target_session,
            "total_turns": total_turns,
            "total_user_characters": total_user_chars,
            "total_assistant_characters": total_assistant_chars,
            "session_duration_minutes": round(duration_minutes, 2),
            "average_user_message_length": round(total_user_chars / total_turns, 1) if total_turns > 0 else 0,
            "average_assistant_message_length": round(total_assistant_chars / total_turns, 1) if total_turns > 0 else 0
        }
    
    def export_chat_history(self, session_id: Optional[str] = None, 
                          format_type: str = "json") -> str:
        """
        Export chat history in specified format
        
        Args:
            session_id: Optional session ID to filter by
            format_type: Export format (json, csv, txt)
            
        Returns:
            Formatted string of chat history
        """
        chat_history = self.get_chat_history(session_id=session_id)
        
        if format_type.lower() == "json":
            return json.dumps(chat_history, indent=2, ensure_ascii=False)
        
        elif format_type.lower() == "txt":
            output_lines = []
            for entry in chat_history:
                timestamp = datetime.fromtimestamp(entry["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                output_lines.append(f"[{timestamp}] User: {entry['user_input']}")
                output_lines.append(f"[{timestamp}] Assistant: {entry['assistant_response']}")
                output_lines.append("")
            return "\n".join(output_lines)
        
        elif format_type.lower() == "csv":
            import csv
            from io import StringIO
            
            output = StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow(["timestamp", "datetime", "session_id", "user_input", "assistant_response"])
            
            # Write data
            for entry in chat_history:
                writer.writerow([
                    entry["timestamp"],
                    entry["datetime"],
                    entry["session_id"],
                    entry["user_input"],
                    entry["assistant_response"]
                ])
            
            return output.getvalue()
        
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def cleanup_old_logs(self, days_to_keep: int = 30) -> None:
        """
        Clean up log files older than specified days
        
        Args:
            days_to_keep: Number of days to keep logs for
        """
        try:
            cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)
            
            for log_file in [self.chat_log_file, self.feedback_log_file]:
                if log_file.exists():
                    self._cleanup_jsonl_file(log_file, cutoff_time)
            
            self.logger.info(f"Cleaned up logs older than {days_to_keep} days")
            
        except Exception as e:
            self.logger.error(f"Error cleaning up logs: {e}")
    
    def _append_to_jsonl(self, file_path: Path, data: Dict[str, Any]) -> None:
        """Append data to JSONL file"""
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(data, ensure_ascii=False) + '\n')
    
    def _cleanup_jsonl_file(self, file_path: Path, cutoff_time: float) -> None:
        """Remove entries from JSONL file older than cutoff time"""
        if not file_path.exists():
            return
        
        temp_file = file_path.with_suffix('.tmp')
        entries_kept = 0
        
        with open(file_path, 'r', encoding='utf-8') as infile, \
             open(temp_file, 'w', encoding='utf-8') as outfile:
            
            for line in infile:
                try:
                    entry = json.loads(line.strip())
                    if entry.get("timestamp", 0) >= cutoff_time:
                        outfile.write(line)
                        entries_kept += 1
                except json.JSONDecodeError:
                    continue
        
        # Replace original file with cleaned version
        temp_file.replace(file_path)
        self.logger.info(f"Kept {entries_kept} entries in {file_path.name}")
    
    def __del__(self):
        """Cleanup when logger is destroyed"""
        try:
            # Log session end
            session_duration = time.time() - self.session_start_time
            self.log_system_event("session_end", {
                "session_id": self.session_id,
                "duration_seconds": round(session_duration, 2)
            })
        except:
            pass