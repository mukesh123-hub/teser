# support_env/app/env.py

from app.models import Observation, Action, StepResult
from app.logger import logger

class SupportTicketEnv:
    def __init__(self, task: dict):
        self.task = task
        self.step_count = 0
        self.done = False

    def reset(self) -> Observation:
        """Resets the environment and returns the initial observation."""
        self.step_count = 0
        self.done = False
        
        ticket_id = self.task.get("ticket_id")
        task_level = self.task.get("task_level")
        
        # Log the reset event
        logger.log_event("reset", ticket_id, task_level)
        
        return Observation(
            ticket_id=ticket_id,
            subject=self.task.get("subject"),
            body=self.task.get("body"),
            customer_tier=self.task.get("customer_tier"),
            history=[],
            step_count=self.step_count
        )

    def step(self, action: Action) -> StepResult:
        """Applies an action, computes reward, and returns the step result."""
        if self.done:
            raise ValueError("Episode already done, call reset()")
            
        self.step_count += 1
        self.done = True
        
        info = {}
        
        # Validation checks
        if action.category not in {"billing", "technical", "account", "general"}:
            reward = -0.1
            info = {"error": "invalid_category"}
        elif action.priority not in {"low", "medium", "high"}:
            reward = -0.1
            info = {"error": "invalid_priority"}
        elif action.action_type not in {"reply", "escalate", "close"}:
            reward = -0.1
            info = {"error": "invalid_action_type"}
        else:
            reward, step_info = self._compute_reward(action)
            info.update(step_info)
        
        ticket_id = self.task.get("ticket_id")
        task_level = self.task.get("task_level")
        
        # Log the step event
        logger.log_event("step", ticket_id, task_level, action=action, reward=reward)
        
        # Convert the action object to a string to satisfy Pydantic's string requirement
        action_str = str(action)
        
        current_obs = Observation(
            ticket_id=ticket_id,
            subject=self.task.get("subject"),
            body=self.task.get("body"),
            customer_tier=self.task.get("customer_tier"),
            history=[action_str],
            step_count=self.step_count
        )
        
        return StepResult(
            observation=current_obs,
            reward=reward,
            done=self.done,
            info=info
        )

    def _compute_reward(self, action: Action) -> tuple[float, dict]:
        """Calculates the reward based on the ground truth and task level."""
        gt = self.task["ground_truth"]
        reward = 0.0
        task_level = self.task.get("task_level")
        info = {}

        if task_level == "hard":
            if action.category == gt.get("category"):
                reward += 0.3
            if action.priority == gt.get("priority"):
                reward += 0.2
            if action.action_type == gt.get("action_type"):
                reward += 0.2
            
            keywords = gt.get("response_keywords", [])
            if not action.response_text:
                info["warning"] = "Empty response_text on hard task"
            elif keywords:
                response_lower = action.response_text.lower()
                matches = sum(1 for kw in keywords if kw.lower() in response_lower)
                if len(keywords) > 0:
                    reward += (matches / len(keywords)) * 0.3
        else:
            if action.category == gt.get("category"):
                reward += 0.3
            if action.priority == gt.get("priority"):
                reward += 0.3
            if action.action_type == gt.get("action_type"):
                reward += 0.4

        return round(reward, 2), info

    def state(self) -> dict:
        """Returns the full internal state of the environment."""
        return {
            "task": self.task,
            "step_count": self.step_count,
            "done": self.done
        }