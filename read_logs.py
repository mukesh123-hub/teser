import os
import json
import glob

def calculate_summary():
    """Reads the latest log file and prints a summary."""
    log_dir = "logs"
    if not os.path.exists(log_dir):
        print(f"Log directory '{log_dir}' does not exist.")
        return

    log_files = glob.glob(os.path.join(log_dir, "session_*.json"))
    if not log_files:
        print("No log files found.")
        return

    # Get the most recent log file based on timestamp in filename or modification time
    latest_log = max(log_files, key=os.path.getmtime)
    print(f"Reading logs from: {latest_log}")

    try:
        with open(latest_log, "r") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Failed to parse json file: {e}")
        return

    resets = [entry for entry in data if entry.get("event") == "reset"]
    steps = [entry for entry in data if entry.get("event") == "step"]

    print("\n=== LATEST SESSION SUMMARY ===")
    print(f"Total Episodes (resets): {len(resets)}")
    print(f"Total Steps Taken: {len(steps)}")
    
    if steps:
        avg_reward = sum(step.get("reward", 0) for step in steps if step.get("reward") is not None) / len(steps)
        print(f"Average Reward: {avg_reward:.2f}")

        print("\n--- Task Performance ---")
        task_levels = set(step.get("task_level", "unknown") for step in steps)
        for level in task_levels:
            level_steps = [s for s in steps if s.get("task_level") == level]
            avg_level_reward = sum(step.get("reward", 0) for step in level_steps if step.get("reward") is not None) / len(level_steps)
            print(f"  {level.capitalize()}: {len(level_steps)} steps, Avg Reward = {avg_level_reward:.2f}")
    
    print("==============================")

if __name__ == "__main__":
    calculate_summary()
