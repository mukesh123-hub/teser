# support_env/tests/test_env.py

import pytest
from app.env import SupportTicketEnv
from app.models import Action

# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

EASY_TASK = {
    "ticket_id": "T001",
    "subject": "I was charged twice for my subscription",
    "body": "Hello, I noticed two charges of $29.99 on my credit card.",
    "customer_tier": "standard",
    "ground_truth": {
        "category": "billing",
        "priority": "high",
        "action_type": "escalate",
    },
    "task_level": "easy",
}

MEDIUM_TASK = {
    "ticket_id": "T002",
    "subject": "Cannot login to my account",
    "body": "I've been trying to login for 2 hours.",
    "customer_tier": "premium",
    "ground_truth": {
        "category": "account",
        "priority": "high",
        "action_type": "escalate",
    },
    "task_level": "medium",
}

HARD_TASK = {
    "ticket_id": "T003",
    "subject": "App crashes on startup after update",
    "body": "Since your latest update the app crashes immediately.",
    "customer_tier": "enterprise",
    "ground_truth": {
        "category": "technical",
        "priority": "high",
        "action_type": "escalate",
        "response_keywords": ["crash", "update", "investigate", "sorry", "team"],
    },
    "task_level": "hard",
}


def make_env(task: dict) -> SupportTicketEnv:
    env = SupportTicketEnv(task)
    env.reset()
    return env


# ---------------------------------------------------------------------------
# Reward tests (easy task, weights: category=0.3, priority=0.3, action=0.4)
# ---------------------------------------------------------------------------

def test_perfect_action_easy():
    """All three fields correct on an easy task → reward == 1.0."""
    env = make_env(EASY_TASK)
    action = Action(category="billing", priority="high", action_type="escalate")
    result = env.step(action)
    assert result.reward == 1.0


def test_wrong_category():
    """Wrong category only → reward == 0.7 (priority 0.3 + action 0.4)."""
    env = make_env(EASY_TASK)
    action = Action(category="technical", priority="high", action_type="escalate")
    result = env.step(action)
    assert result.reward == 0.7


def test_wrong_priority():
    """Wrong priority only → reward == 0.7 (category 0.3 + action 0.4)."""
    env = make_env(EASY_TASK)
    action = Action(category="billing", priority="low", action_type="escalate")
    result = env.step(action)
    assert result.reward == 0.7


def test_wrong_action_type():
    """Wrong action_type only → reward == 0.6 (category 0.3 + priority 0.3)."""
    env = make_env(EASY_TASK)
    action = Action(category="billing", priority="high", action_type="close")
    result = env.step(action)
    assert result.reward == 0.6


def test_all_wrong():
    """All fields wrong → reward == 0.0."""
    env = make_env(EASY_TASK)
    action = Action(category="technical", priority="low", action_type="close")
    result = env.step(action)
    assert result.reward == 0.0


# ---------------------------------------------------------------------------
# Episode lifecycle tests
# ---------------------------------------------------------------------------

def test_done_after_one_step():
    """Environment should be done after a single step."""
    env = make_env(EASY_TASK)
    action = Action(category="billing", priority="high", action_type="escalate")
    result = env.step(action)
    assert result.done is True


def test_reset_clears_state():
    """After reset, step_count should be 0 and done should be False."""
    env = SupportTicketEnv(EASY_TASK)
    env.reset()

    # Take a step to mutate state
    env.step(Action(category="billing", priority="high", action_type="escalate"))
    assert env.step_count == 1
    assert env.done is True

    # Reset and verify clean state
    obs = env.reset()
    assert env.step_count == 0
    assert env.done is False
    assert obs.step_count == 0
    assert obs.history == []


# ---------------------------------------------------------------------------
# Hard task — response keyword bonus
# ---------------------------------------------------------------------------

def test_hard_task_response_bonus():
    """
    Hard task with correct category/priority/action_type and a response text
    containing all 5 keywords should yield reward > 0.7.

    Breakdown:
      category  = 0.3
      priority  = 0.2
      action    = 0.2
      keywords  = 5/5 * 0.3 = 0.3
      total     = 1.0
    """
    env = make_env(HARD_TASK)
    action = Action(
        category="technical",
        priority="high",
        action_type="escalate",
        response_text=(
            "We're sorry to hear the app crash after the latest update. "
            "Our team will investigate this immediately."
        ),
    )
    result = env.step(action)
    assert result.reward > 0.7, f"Expected reward > 0.7, got {result.reward}"
    # With all 5 keywords matched the maximum is 1.0
    assert result.reward == 1.0
