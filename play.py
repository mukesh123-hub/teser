# support_env/play.py

import sys
from app.tasks import TASKS
from app.env import SupportTicketEnv
from app.models import Action
from app.grader import Grader

VALID_CATEGORIES = ["billing", "technical", "account", "general"]
VALID_PRIORITIES = ["low", "medium", "high"]
VALID_ACTION_TYPES = ["reply", "escalate", "close"]

def prompt_choice(prompt_text: str, valid_options: list[str]) -> str:
    """Interactively ask the user for a choice among valid options."""
    while True:
        try:
            choice = input(f"{prompt_text} ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting game.")
            sys.exit(0)
            
        if choice in valid_options:
            return choice
        print(f"  [!] Invalid choice. Valid options: {', '.join(valid_options)}")

def prompt_text(prompt_text: str) -> str:
    """Interactively ask the user for an open-ended text string."""
    try:
        return input(prompt_text).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nExiting game.")
        sys.exit(0)

def play_game() -> None:
    print("\n" + "="*40)
    print("  Welcome to Support Ticket Triage")
    print("="*40)
    
    grader = Grader()
    scores = []
    
    task_idx = 0
    while task_idx < len(TASKS):
        task = TASKS[task_idx]
        env = SupportTicketEnv(task)
        obs = env.reset()
        
        print("\n" + "="*32)
        print(f"🎫 TICKET #{obs.ticket_id} [{obs.customer_tier} tier]")
        print(f"Subject: {obs.subject}")
        print(f"Body: {obs.body}")
        level = task.get("task_level", "medium")
        print(f"Task Level: {level}")
        print("="*32)
        
        category = prompt_choice("Your category (billing/technical/account/general):", VALID_CATEGORIES)
        priority = prompt_choice("Your priority (low/medium/high):", VALID_PRIORITIES)
        action_type = prompt_choice("Your action (reply/escalate/close):", VALID_ACTION_TYPES)
        
        response = ""
        if level == "hard":
            response = prompt_text("Your response text (optional): ")
        else:
            print("Response text: (Skipped for non-hard tasks)")
            
        action = Action(
            category=category,
            priority=priority,
            action_type=action_type,
            response_text=response
        )
        
        # Step environment to log and retrieve formal reward
        result = env.step(action)
        
        # Pull verbose breakdown from Grader
        gt = task.get("ground_truth", {})
        breakdown = grader.grade(level, action, gt)
        
        print("\n--- Score Breakdown ---")
        
        # Format the grader logs nicely
        for line in breakdown["feedback"].split(" | "):
            print(f"  {line}")
            
        if "error" in result.info:
            print(f"  Environment Error: {result.info['error']}")
        elif "warning" in result.info:
            print(f"  Warning: {result.info['warning']}")
            
        scores.append(result.reward)
        
        # Loop for navigation command
        while True:
            try:
                next_action = input("\n[N]ext ticket, [R]etry same ticket, [Q]uit? ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting game.")
                sys.exit(0)
            
            if next_action in ['n', 'next']:
                task_idx += 1
                break
            elif next_action in ['r', 'retry']:
                scores.pop()  # Drop score for the retry
                break
            elif next_action in ['q', 'quit']:
                task_idx = len(TASKS)  # Escapes outer loop
                break
            else:
                print("  [!] Invalid choice.")
                
    # Final game tally
    print("\n" + "="*40)
    print("  GAME OVER")
    print("="*40)
    if scores:
        print(f"Tickets resolved: {len(scores)}")
        print(f"Average final score: {sum(scores)/len(scores):.2f}")
    else:
        print("No tickets resolved.")

if __name__ == "__main__":
    play_game()
