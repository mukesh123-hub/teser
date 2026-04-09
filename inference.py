# support_env/inference.py

from app.tasks import TASKS
from app.env import SupportTicketEnv
from app.models import Action

def run_baseline():
    print("[START] Running baseline inference...")
    
    total_score = 0.0
    num_tasks = len(TASKS)
    
    for task in TASKS:
        # a. Create env, call reset()
        env = SupportTicketEnv(task)
        env.reset()
        
        # b. Build an Action using ground truth values directly
        gt = task["ground_truth"]
        task_level = task.get("task_level")
        
        # To get the max score on the hard task, we must include all response keywords
        perfect_response = ""
        if "response_keywords" in gt:
            perfect_response = " ".join(gt["response_keywords"])
            
        action = Action(
            category=gt.get("category"),
            priority=gt.get("priority"),
            action_type=gt.get("action_type"),
            response_text=perfect_response
        )
        
        # c. Call env.step(action)
        step_result = env.step(action)
        reward = step_result.reward
        total_score += reward
        
        # d. Print: [STEP] task={task_level} score={reward}
        print(f"[STEP] task={task_level} score={reward}")
        
    print("[END] Baseline inference complete.")
    
    # 4. Print average score at the end
    avg_score = total_score / num_tasks
    print(f"Average Score: {avg_score:.2f}")

if __name__ == "__main__":
    run_baseline()