import os
import json
import textwrap
from typing import List, Optional
from openai import OpenAI
from app.tasks import TASKS
from app.env import SupportTicketEnv
from app.models import Action

# Mandatory environment variables as per OpenEnv spec
API_BASE_URL = os.getenv("API_BASE_URL") or "https://router.huggingface.co/v1"
MODEL_NAME = os.getenv("MODEL_NAME") or "Qwen/Qwen2.5-72B-Instruct"
HF_TOKEN = os.getenv("HF_TOKEN") or ""
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or HF_TOKEN

BENCHMARK = "support-ticket-triage"
SUCCESS_SCORE_THRESHOLD = 0.5

# Initialize OpenAI Client
client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=API_BASE_URL
)

SYSTEM_PROMPT = textwrap.dedent("""
    You are a customer support triage assistant. 
    Your goal is to analyze support tickets and provide a structured resolution.

    Return ONLY a JSON object with:
    - category: billing | technical | account | general
    - priority: low | medium | high
    - action_type: reply | escalate | close
    - response_text: (string) short resolution message
""").strip()

def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)

def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    error_val = error if error else "null"
    done_val = str(done).lower()
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )

def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}", flush=True)

def get_model_action(subject: str, body: str, tier: str) -> Action:
    """Ask the LLM for the triage action."""
    user_prompt = f"Ticket:\nSubject: {subject}\nBody: {body}\nTier: {tier}"
    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"}
        )
        content = completion.choices[0].message.content or "{}"
        data = json.loads(content)
        # Ensure it fits the Pydantic model
        return Action(
            category=data.get("category", "general"),
            priority=data.get("priority", "low"),
            action_type=data.get("action_type", "reply"),
            response_text=data.get("response_text", "")
        )
    except Exception as e:
        return Action(category="general", priority="low", action_type="reply", response_text=f"Error: {e}")

def run_inference():
    # Overall performance tracking across all 3 tasks
    all_task_scores = []

    for task_data in TASKS:
        task_name = task_data.get("ticket_id", "unknown")
        env = SupportTicketEnv(task_data)
        
        log_start(task=task_name, env=BENCHMARK, model=MODEL_NAME)
        
        rewards = []
        steps_taken = 0
        success = False
        
        try:
            obs = env.reset()
            
            # This environment is currently single-step, but we follow the loop pattern
            for step in range(1, 2): # MAX_STEPS = 1 for this env
                action_obj = get_model_action(obs.subject, obs.body, obs.customer_tier)
                
                # Convert action object down to string for logging
                action_str = f"category={action_obj.category},priority={action_obj.priority},action_type={action_obj.action_type}"
                
                result = env.step(action_obj)
                
                reward = result.reward
                done = result.done
                error = result.info.get("error", None)
                
                rewards.append(reward)
                steps_taken = step
                
                log_step(step=step, action=action_str, reward=reward, done=done, error=error)
                
                if done:
                    break
            
            # Score is the max reward obtained in this task (max was 1.0)
            task_score = sum(rewards) / len(rewards) if rewards else 0.0
            success = task_score >= SUCCESS_SCORE_THRESHOLD
            all_task_scores.append(task_score)
            
        finally:
            log_end(success=success, steps=steps_taken, score=task_score, rewards=rewards)

    avg_final_score = sum(all_task_scores) / len(all_task_scores) if all_task_scores else 0.0
    print(f"\nFinal Aggregate Score: {avg_final_score:.2f}")

if __name__ == "__main__":
    run_inference()