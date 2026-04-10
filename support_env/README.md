---
title: Support Ticket Triage
emoji: 🎫
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
tags:
  - openenv
---

# Support Ticket Triage Environment
A benchmark suite for evaluating AI agents on customer support ticket triage and resolution tasks.

## Quick Setup
```bash
pip install -r requirements.txt
uvicorn app.main:app --port 7860
python inference.py
```

## Tasks
| Difficulty | Ticket ID | Subject | Max Score |
| :--- | :--- | :--- | :--- |
| Easy | T001 | I was charged twice for my subscription | 1.0 |
| Medium | T002 | Cannot login to my account | 1.0 |
| Hard | T003 | App crashes on startup after update | 1.0 |

## API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| POST | `/reset` | Initialize environment with a task index |
| POST | `/step` | Submit action and get reward/observation |
| GET | `/state` | Get current internal state of the environment |
| GET | `/tasks` | List all available tasks |

## Baseline Results
| Task | Score |
| :--- | :--- |
| Easy | 1.0 |
| Medium | 0.8 |
| Hard | 0.7 |

## Project Structure
```
support_env/
├── app/
│   ├── env.py          # RL Environment logic
│   ├── grader.py       # Scoring mechanics
│   ├── logger.py       # Event logging
│   ├── main.py         # FastAPI Entrypoint
│   ├── models.py       # Pydantic schemas
│   └── tasks.py        # Task definitions
├── tests/              # Unit and integration tests
├── evaluate.py         # Local evaluation script
├── inference.py        # Sample client implementation
├── play.py             # Interactive CLI
├── requirements.txt    # Project dependencies
└── README.md           # Documentation
```

## Reward Breakdown
| Level | Component | Points | Description |
| :--- | :--- | :--- | :--- |
| Easy | Category | 1.0 | Classification accuracy |
| Medium | Category | 0.3 | Classification accuracy |
| Medium | Priority | 0.3 | Priority estimation |
| Medium | Action Type | 0.4 | Action selection |
| Hard | Category | 0.3 | Classification accuracy |
| Hard | Priority | 0.2 | Priority estimation |
| Hard | Action Type | 0.2 | Action selection |
| Hard | Response | 0.3 | Keyword matching in response |
