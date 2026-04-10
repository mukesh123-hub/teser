import sys
import os
import yaml
import random
from pathlib import Path

# Ensure project root is in sys.path to allow imports from 'app'
# This script is located in support_env/smoke_test.py
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent
sys.path.append(str(project_root))

def run_smoke_test():
    checks = []
    
    # 1. Models import OK
    try:
        from app.models import Observation, Action, StepResult
        from app.tasks import TASKS
        from app.env import SupportTicketEnv
        from app.grader import Grader
        from app.logger import logger
        checks.append(("Models import", True))
    except Exception as e:
        checks.append(("Models import", False))
        print(f"Import Error: {e}")
        return

    # 2. Tasks load OK
    try:
        checks.append(("Tasks load", len(TASKS) == 3))
    except:
        checks.append(("Tasks load", False))

    # 3. Env reset/step OK
    try:
        task = TASKS[0]
        env = SupportTicketEnv(task)
        obs = env.reset()
        action = Action(
            category=task["ground_truth"]["category"],
            priority=task["ground_truth"]["priority"],
            action_type=task["ground_truth"]["action_type"]
        )
        res = env.step(action)
        checks.append(("Env reset/step", res.reward == 1.0))
    except:
        checks.append(("Env reset/step", False))

    # 4. Grader works OK
    try:
        grader = Grader()
        task = TASKS[1] # Medium
        action = Action(
            category=task["ground_truth"]["category"],
            priority=task["ground_truth"]["priority"],
            action_type=task["ground_truth"]["action_type"]
        )
        grade = grader.grade(task["task_level"], action, task["ground_truth"])
        checks.append(("Grader works", grade["total_score"] == 1.0))
    except:
        checks.append(("Grader works", False))

    # 5. Logger works OK
    try:
        # Check if a log file was created (the import of logger already initializes one)
        log_dir = project_root / "logs"
        log_files = [f for f in os.listdir(log_dir) if f.endswith(".json")]
        checks.append(("Logger works", len(log_files) > 0))
    except:
        checks.append(("Logger works", False))

    # 6. YAML config OK
    try:
        yaml_path = project_root / "openenv.yaml"
        with open(yaml_path, "r") as f:
            config = yaml.safe_load(f)
        checks.append(("YAML config", config.get("name") == "support-ticket-triage"))
    except:
        checks.append(("YAML config", False))

    # 7. Inference OK (Perfect Agent vs Random Agent check)
    try:
        # Perfect run on hard task
        task = TASKS[2]
        env = SupportTicketEnv(task)
        env.reset()
        p_action = Action(
            category=task["ground_truth"]["category"],
            priority=task["ground_truth"]["priority"],
            action_type=task["ground_truth"]["action_type"],
            response_text=" ".join(task["ground_truth"]["response_keywords"])
        )
        res_p = env.step(p_action)
        
        # Random run
        env = SupportTicketEnv(task)
        env.reset()
        r_action = Action(category="wrong", priority="low", action_type="close")
        res_r = env.step(r_action)
        
        checks.append(("Inference", res_p.reward == 1.0 and res_r.reward < 1.0))
    except:
        checks.append(("Inference", False))

    # Print Report
    print("=======================")
    print("SMOKE TEST RESULTS")
    print("=======================")
    all_passed = True
    for name, passed in checks:
        status = "✅" if passed else "❌"
        print(f"{status} {name} OK" if passed else f"{status} {name} FAILED")
        if not passed:
            all_passed = False
    
    print("=======================")
    if all_passed:
        print("ALL CHECKS PASSED ✅")
    else:
        print("SOME CHECKS FAILED ❌")
    print("=======================")

if __name__ == "__main__":
    run_smoke_test()
