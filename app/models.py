from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class Observation(BaseModel):
    ticket_id: str
    subject: str
    body: str
    customer_tier: str
    history: List[str]
    step_count: int


class Action(BaseModel):
    category: str
    priority: str
    action_type: str
    response_text: Optional[str] = ""


class StepResult(BaseModel):
    observation: Observation
    reward: float
    done: bool
    info: Dict[str, Any]
