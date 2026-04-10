# support_env/app/main.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List

from app.env import SupportTicketEnv
from app.tasks import TASKS
from app.models import Action, Observation, StepResult

app = FastAPI(title="Support Ticket Environment API")

# Global dictionary to store active environments
envs: Dict[str, SupportTicketEnv] = {}

class ResetRequest(BaseModel):
    task_index: int = 0

class StepRequest(BaseModel):
    ticket_id: str
    action: Action

@app.post("/reset", response_model=Observation)
def reset_environment(request: ResetRequest):
    """Creates a new environment for the specified task index and returns the initial observation."""
    if request.task_index < 0 or request.task_index >= len(TASKS):
        raise HTTPException(status_code=400, detail=f"Invalid task_index. Must be between 0 and {len(TASKS) - 1}.")
    
    task = TASKS[request.task_index]
    ticket_id = task.get("ticket_id")
    
    # Initialize the environment
    env = SupportTicketEnv(task)
    observation = env.reset()
    
    # Store in the global dictionary
    envs[ticket_id] = env
    
    return observation

@app.post("/step", response_model=StepResult)
def step_environment(request: StepRequest):
    """Applies an action to the specified environment and returns the step result."""
    if request.ticket_id not in envs:
        raise HTTPException(status_code=404, detail=f"Environment with ticket_id '{request.ticket_id}' not found. Call /reset first.")
    
    env = envs[request.ticket_id]
    
    try:
        step_result = env.step(request.action)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    return step_result

@app.get("/state/{ticket_id}")
def get_state(ticket_id: str):
    """Returns the full internal state of the environment."""
    if ticket_id not in envs:
        raise HTTPException(status_code=404, detail=f"Environment with ticket_id '{ticket_id}' not found.")
    
    return envs[ticket_id].state()

@app.get("/tasks", response_model=List[Dict[str, Any]])
def get_tasks():
    """Returns a list of all available tasks with the ground_truth removed."""
    safe_tasks = []
    for task in TASKS:
        # Create a shallow copy to avoid modifying the original TASKS dictionary
        safe_task = task.copy()
        # Remove the ground_truth key if it exists
        safe_task.pop("ground_truth", None)
        safe_tasks.append(safe_task)
        
    return safe_tasks