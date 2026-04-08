import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


# ---------------- GEMINI CALL ----------------
def call_gemini(prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={API_KEY}"

    headers = {
        "Content-Type": "application/json"
    }

    data = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ]
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code != 200:
        raise Exception(response.text)

    result = response.json()

    return result["candidates"][0]["content"]["parts"][0]["text"]


# ---------------- PRIMARY AGENT ----------------
def primary_agent(user_input):
    prompt = f"""
    Decide intent:
    - TASK
    - SCHEDULER
    - WORKFLOW (for planning full day / multiple steps)

    Return ONE word only.

    Input: {user_input}
    """

    decision = call_gemini(prompt).strip().upper()

    if "WORKFLOW" in decision:
        return workflow_agent(user_input)

    elif "TASK" in decision:
        return task_agent(user_input)

    else:
        return scheduler_agent(user_input)

# ---------------- TASK AGENT ----------------
def task_agent(user_input):
    prompt = f"""
    Extract task details.

    Return ONLY JSON (no backticks, no explanation):

    {{
        "title": "...",
        "description": "..."
    }}

    Input: {user_input}
    """

    output = call_gemini(prompt)

    return {
        "agent": "task",
        "output": output
    }


# ---------------- SCHEDULER AGENT ----------------
def scheduler_agent(user_input):
    prompt = f"""
    Extract schedule details.

    Return ONLY JSON (no backticks, no explanation):

    {{
        "event": "...",
        "time": "..."
    }}

    Input: {user_input}
    """

    output = call_gemini(prompt)

    return {
        "agent": "scheduler",
        "output": output
    }

def workflow_agent(user_input):
    # Step 1: Generate tasks
    task_prompt = f"""
    Break this into 3-5 actionable tasks.

    Return JSON:
    {{
        "tasks": ["...", "..."]
    }}

    Input: {user_input}
    """

    task_output = call_gemini(task_prompt)

    # Step 2: Schedule tasks
    schedule_prompt = f"""
    Create a simple schedule for these tasks.

    Return JSON:
    {{
        "schedule": [
            {{"task": "...", "time": "..."}}
        ]
    }}

    Tasks: {task_output}
    """

    schedule_output = call_gemini(schedule_prompt)

    return {
        "agent": "workflow",
        "tasks": task_output,
        "schedule": schedule_output
    }