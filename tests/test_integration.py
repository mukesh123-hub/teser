# support_env/tests/test_integration.py

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.tasks import TASKS
from app.env import SupportTicketEnv
from app.models import Action

client = TestClient(app)

# ---------------------------------------------------------------------------
# Core Environment Engine Tests
# ---------------------------------------------------------------------------

def test_full_easy_episode():
    # Find the easy task
    easy_task = next(t for t in TASKS if t.get("task_level") == "easy")
    env = SupportTicketEnv(easy_task)
    
    obs = env.reset()
    assert obs.step_count == 0
    assert not env.done
    
    gt = easy_task["ground_truth"]
    action = Action(
        category=gt["category"],
        priority=gt["priority"],
        action_type=gt["action_type"]
    )
    
    res = env.step(action)
    
    assert res.done is True
    assert res.reward == 1.0  # Perfect match


def test_full_medium_episode():
    medium_task = next(t for t in TASKS if t.get("task_level") == "medium")
    env = SupportTicketEnv(medium_task)
    env.reset()
    
    gt = medium_task["ground_truth"]
    
    # Partial match: correct category and priority, wrong action
    action = Action(
        category=gt["category"],
        priority=gt["priority"],
        action_type="reply" if gt["action_type"] != "reply" else "close"
    )
    
    res = env.step(action)
    
    assert res.done is True
    assert 0.0 < res.reward < 1.0  # Will be a partial score


def test_full_hard_episode_with_response():
    hard_task = next(t for t in TASKS if t.get("task_level") == "hard")
    env = SupportTicketEnv(hard_task)
    env.reset()
    
    gt = hard_task["ground_truth"]
    keywords = gt.get("response_keywords", [])
    
    # Inject exactly the keywords to secure response bonus
    action = Action(
        category=gt["category"],
        priority=gt["priority"],
        action_type=gt["action_type"],
        response_text=" ".join(keywords)
    )
    
    res = env.step(action)
    
    assert res.done is True
    assert res.reward == 1.0


# ---------------------------------------------------------------------------
# FastAPI Endpoints Tests
# ---------------------------------------------------------------------------

def test_api_reset_endpoint():
    response = client.post("/reset", json={"task_index": 0})
    assert response.status_code == 200
    data = response.json()
    assert "ticket_id" in data
    assert "subject" in data
    assert "body" in data
    assert "history" in data
    assert data["step_count"] == 0


def test_api_step_endpoint():
    # Setup - must reset first to get an active environment created inline
    response = client.post("/reset", json={"task_index": 0})
    assert response.status_code == 200
    ticket_id = response.json()["ticket_id"]
    
    # Send a step action that exactly matches the easy task gt
    step_data = {
        "ticket_id": ticket_id,
        "action": {
            "category": "billing",
            "priority": "high",
            "action_type": "escalate"
        }
    }
    step_response = client.post("/step", json=step_data)
    
    assert step_response.status_code == 200
    step_result = step_response.json()
    
    assert "reward" in step_result
    assert "done" in step_result
    assert step_result["done"] is True
    assert step_result["reward"] == 1.0


def test_api_tasks_endpoint():
    response = client.get("/tasks")
    assert response.status_code == 200
    tasks = response.json()
    
    assert len(tasks) == 3
    
    for task in tasks:
        # Crucial check: Ground truth should NEVER be leaked
        assert "ground_truth" not in task
