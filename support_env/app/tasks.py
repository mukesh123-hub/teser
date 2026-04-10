# support_env/app/tasks.py

TASKS = [
    {
        "ticket_id": "T001",
        "subject": "I was charged twice for my subscription",
        "body": "Hello, I noticed two charges of $29.99 on my credit card this month for the same subscription. Please help.",
        "customer_tier": "standard",
        "ground_truth": {
            "category": "billing",
            "priority": "high",
            "action_type": "escalate"
        },
        "task_level": "easy"
    },
    {
        "ticket_id": "T002",
        "subject": "Cannot login to my account",
        "body": "I've been trying to login for 2 hours. I reset my password twice but still get an error saying invalid credentials.",
        "customer_tier": "premium",
        "ground_truth": {
            "category": "account",
            "priority": "high",
            "action_type": "escalate"
        },
        "task_level": "medium"
    },
    {
        "ticket_id": "T003",
        "subject": "App crashes on startup after update",
        "body": "Since your latest update (v2.3.1), the app crashes immediately when I try to open it. I'm on iPhone 14, iOS 17. This is urgent as I use it for work.",
        "customer_tier": "enterprise",
        "ground_truth": {
            "category": "technical",
            "priority": "high",
            "action_type": "escalate",
            "response_keywords": ["crash", "update", "investigate", "sorry", "team"]
        },
        "task_level": "hard"
    }
]