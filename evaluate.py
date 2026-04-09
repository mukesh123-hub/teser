# support_env/evaluate.py

import random
from app.tasks import TASKS
from app.env import SupportTicketEnv
from app.models import Action

# ---------------------------------------------------------------------------
# Valid option pools for the RandomAgent
# ---------------------------------------------------------------------------

CATEGORIES  = ["billing", "account", "technical", "shipping", "general"]
PRIORITIES  = ["low", "medium", "high", "critical"]
ACTION_TYPES = ["close", "escalate", "reply", "refund", "reassign"]
RESPONSE_POOL = [
    "We are sorry for the inconvenience and will look into this.",
    "Thank you for reaching out. Our team will investigate the crash after the update.",
    "Please try resetting your password again.",
    "A refund has been issued to your account.",
    "We have escalated this to the relevant team.",
]

NUM_RUNS = 3


# ---------------------------------------------------------------------------
# Agent definitions
# ---------------------------------------------------------------------------

class PerfectAgent:
    """Always returns the exact ground-truth action."""

    def act(self, task: dict) -> Action:
        gt = task["ground_truth"]
        response_text = " ".join(gt.get("response_keywords", []))
        return Action(
            category=gt["category"],
            priority=gt["priority"],
            action_type=gt["action_type"],
            response_text=response_text,
        )


class RandomAgent:
    """Picks uniformly at random from valid option pools."""

    def __init__(self, seed: int | None = None):
        self._rng = random.Random(seed)

    def act(self, task: dict) -> Action:
        return Action(
            category=self._rng.choice(CATEGORIES),
            priority=self._rng.choice(PRIORITIES),
            action_type=self._rng.choice(ACTION_TYPES),
            response_text=self._rng.choice(RESPONSE_POOL),
        )


# ---------------------------------------------------------------------------
# Evaluation runner
# ---------------------------------------------------------------------------

def evaluate_agent(agent, task: dict, num_runs: int = NUM_RUNS) -> list[float]:
    """Run the agent against a single task `num_runs` times, return reward list."""
    scores: list[float] = []
    for _ in range(num_runs):
        env = SupportTicketEnv(task)
        env.reset()
        action = agent.act(task)
        result = env.step(action)
        scores.append(result.reward)
    return scores


def check_determinism(scores: list[float]) -> bool:
    """Return True if all runs produced the same score."""
    return len(set(scores)) == 1


# ---------------------------------------------------------------------------
# Report printer
# ---------------------------------------------------------------------------

COL_TASK  = 10
COL_AGENT = 12
COL_RUN   = 6
COL_AVG   = 6

def _row(*cells) -> str:
    task, agent, *runs, avg = cells
    run_cols = "".join(f"{str(r):<{COL_RUN}}" for r in runs)
    return f"{str(task):<{COL_TASK}}| {str(agent):<{COL_AGENT}}| {run_cols}| {str(avg):<{COL_AVG}}"

def print_report(rows: list[dict]) -> None:
    header = _row(
        "Task", "Agent",
        *[f"Run{i+1}" for i in range(NUM_RUNS)],
        "Avg"
    )
    separator = "-" * len(header)

    print("\n=== EVALUATION REPORT ===")
    print(header)
    print(separator)

    for row in rows:
        scores = row["scores"]
        avg    = round(sum(scores) / len(scores), 2)
        det    = check_determinism(scores)
        run_vals = [f"{s:.1f}" for s in scores]
        line = _row(row["task_level"], row["agent_name"], *run_vals, f"{avg:.2f}")
        det_marker = " [det OK]" if det else " [det X]"
        print(line + det_marker)

    print(separator)
    print("[det OK] = deterministic (same score every run)  [det X] = non-deterministic\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    agents = [
        ("perfect", PerfectAgent()),
        ("random",  RandomAgent(seed=42)),
    ]

    rows: list[dict] = []

    for task in TASKS:
        task_level = task.get("task_level", "unknown")
        for agent_name, agent in agents:
            scores = evaluate_agent(agent, task, num_runs=NUM_RUNS)
            rows.append({
                "task_level": task_level,
                "agent_name": agent_name,
                "scores":     scores,
            })

    print_report(rows)

    # --- Determinism summary ---
    perfect_rows = [r for r in rows if r["agent_name"] == "perfect"]
    all_det = all(check_determinism(r["scores"]) for r in perfect_rows)
    print("Determinism check (PerfectAgent):", "PASS" if all_det else "FAIL")


if __name__ == "__main__":
    main()
