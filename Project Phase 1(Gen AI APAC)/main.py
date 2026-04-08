from fastapi import FastAPI
from pydantic import BaseModel
from agents import primary_agent
from db import init_db, insert_task, insert_event
import json
import re
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
init_db()


class UserInput(BaseModel):
    text: str


@app.get("/")
def root():
    return {"message": "Multi-Agent Productivity API running 🚀"}


# -------- CLEAN JSON --------
def clean_json(text):
    try:
        text = re.sub(r"```json|```", "", text).strip()
        return json.loads(text)
    except:
        return {"raw": text}


# -------- MAIN PROCESS --------
@app.post("/process")
def process_input(user: UserInput):
    try:
        result = primary_agent(user.text)

        # 🔥 WORKFLOW CASE (no single output field)
        if result["agent"] == "workflow":
            tasks = clean_json(result["tasks"])
            schedule = clean_json(result["schedule"])

            return {
                "status": "success",
                "agent_used": "workflow",
                "data": {
                    "tasks": tasks,
                    "schedule": schedule
                }
            }

        # 🔥 NORMAL CASE (task / scheduler)
        data = clean_json(result["output"])

        # STORE IN DB
        if result["agent"] == "task":
            insert_task(data.get("title"), data.get("description"))

        elif result["agent"] == "scheduler":
            insert_event(data.get("event"), data.get("time"))

        return {
            "status": "success",
            "agent_used": result["agent"],
            "data": data
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }
import os

port = int(os.environ.get("PORT", 8000))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
