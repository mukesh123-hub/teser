# support_env/app/grader.py

from app.models import Action


class Grader:
    """Evaluates an agent's action against ground truth for a given task level."""

    # Score weights per component
    _WEIGHTS = {
        "easy": {
            "category": 1.0,
            "priority": 0.0,
            "action":   0.0,
            "response": 0.0,
        },
        "medium": {
            "category": 0.3,
            "priority": 0.3,
            "action":   0.4,
            "response": 0.0,
        },
        "hard": {
            "category": 0.3,
            "priority": 0.2,
            "action":   0.2,
            "response": 0.3,
        },
    }

    def grade(self, task_level: str, action: Action, ground_truth: dict) -> dict:
        """
        Evaluate an action against ground truth.

        Args:
            task_level:   One of "easy", "medium", or "hard".
            action:       The Action object produced by the agent.
            ground_truth: Dict containing expected category, priority,
                          action_type, and optional response_keywords.

        Returns:
            A dict with total_score, per-component scores, and human-readable feedback.
        """
        weights = self._WEIGHTS.get(task_level, self._WEIGHTS["medium"])
        feedback_lines: list[str] = []

        # --- Category ---
        category_correct = action.category == ground_truth.get("category")
        category_score = weights["category"] if category_correct else 0.0
        feedback_lines.append(
            f"Category: {'✓' if category_correct else '✗'} "
            f"(got '{action.category}', expected '{ground_truth.get('category')}') "
            f"→ {category_score:.2f}"
        )

        # --- Priority ---
        priority_correct = action.priority == ground_truth.get("priority")
        priority_score = weights["priority"] if priority_correct else 0.0
        if weights["priority"] > 0:
            feedback_lines.append(
                f"Priority: {'✓' if priority_correct else '✗'} "
                f"(got '{action.priority}', expected '{ground_truth.get('priority')}') "
                f"→ {priority_score:.2f}"
            )

        # --- Action type ---
        action_correct = action.action_type == ground_truth.get("action_type")
        action_score = weights["action"] if action_correct else 0.0
        if weights["action"] > 0:
            feedback_lines.append(
                f"Action type: {'✓' if action_correct else '✗'} "
                f"(got '{action.action_type}', expected '{ground_truth.get('action_type')}') "
                f"→ {action_score:.2f}"
            )

        # --- Response (hard tasks only) ---
        response_score = 0.0
        if task_level == "hard":
            keywords: list[str] = ground_truth.get("response_keywords", [])
            if keywords:
                response_text = action.response_text or ""
                response_lower = response_text.lower()
                matched = [kw for kw in keywords if kw.lower() in response_lower]
                response_score = round((len(matched) / len(keywords)) * weights["response"], 4)
                feedback_lines.append(
                    f"Response keywords: {len(matched)}/{len(keywords)} matched "
                    f"({', '.join(matched) or 'none'}) → {response_score:.2f}"
                )
            else:
                feedback_lines.append("Response keywords: N/A (none defined) → 0.00")

        total_score = round(category_score + priority_score + action_score + response_score, 4)

        feedback_lines.insert(0, f"Task level: {task_level} | Total score: {total_score:.2f}")
        feedback = " | ".join(feedback_lines)

        return {
            "total_score":     total_score,
            "category_score":  round(category_score, 4),
            "priority_score":  round(priority_score, 4),
            "action_score":    round(action_score, 4),
            "response_score":  round(response_score, 4),
            "feedback":        feedback,
        }
