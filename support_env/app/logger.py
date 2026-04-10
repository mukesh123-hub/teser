# support_env/app/logger.py

import os
import json
from datetime import datetime, timezone

class SessionLogger:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = os.path.join(self.log_dir, f"session_{timestamp}.json")
        
        # Initialize an empty JSON array
        with open(self.log_file, "w") as f:
            json.dump([], f)

    def log_event(self, event: str, ticket_id: str, task_level: str, action=None, reward=None):
        action_data = None
        if action:
            # Handle Pydantic model serialization (supports both v1 and v2)
            action_data = action.model_dump() if hasattr(action, "model_dump") else action.dict()

        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "ticket_id": ticket_id,
            "action": action_data,
            "reward": reward,
            "task_level": task_level
        }

        # Read, append, and rewrite the JSON array
        try:
            with open(self.log_file, "r+") as f:
                data = json.load(f)
                data.append(entry)
                f.seek(0)
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Logging failed: {e}")

# Global logger instance
logger = SessionLogger()