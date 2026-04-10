## Submission Checklist

### Core Requirements
- [x] env.py with reset(), step(), state()
- [x] 3 tasks (easy, medium, hard)
- [x] Reward function (0.0 to 1.0)
- [x] Deterministic scoring
- [x] Pydantic typed models
- [x] openenv.yaml defined
- [x] baseline inference.py script
- [x] FastAPI server on port 7860

### Bonus
- [x] Grader with detailed breakdown
- [x] Unit tests (pytest)
- [x] Integration tests
- [x] Input validation
- [x] Session logging
- [x] Interactive CLI (play.py)
- [x] Evaluation runner
- [x] Smoke test

### Baseline Scores
| Task   | Level  | Score |
|--------|--------|-------|
| T001   | Easy   | 1.0   |
| T002   | Medium | 1.0   |
| T003   | Hard   | 0.7   |

### How to Run
**Step 1:** `pip install -r requirements.txt`  
**Step 2:** `python support_env/smoke_test.py`  
**Step 3:** `python inference.py`  
**Step 4:** `uvicorn app.main:app --port 7860`
