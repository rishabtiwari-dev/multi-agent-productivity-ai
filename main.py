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

init_db()


class UserInput(BaseModel):
    text: str


@app.get("/")
def root():
    return {"message": "Multi-Agent Productivity API running 🚀"}


def clean_json(text):
    try:
        if not text:
            return {}
        text = re.sub(r"```json|```", "", text).strip()
        return json.loads(text)
    except:
        return {}


@app.post("/process")
async def process_input(user: UserInput):
    try:
        result = primary_agent(user.text)

        if not isinstance(result, dict):
            return {"status": "error", "error": "Invalid AI response"}

        agent = result.get("agent")

        if agent == "workflow":
            data = clean_json(result.get("tasks"))

            return {
                "status": "success",
                "agent_used": "workflow",
                "data": {
                    "tasks": data.get("tasks", []),
                    "schedule": data.get("schedule", [])
                }
            }

        data = clean_json(result.get("output"))

        if agent == "task":
            insert_task(data.get("title", ""), data.get("description", ""))

        elif agent == "scheduler":
            insert_event(data.get("event", ""), data.get("time", ""))

        return {
            "status": "success",
            "agent_used": agent,
            "data": data
        }

    except Exception as e:
        return {"status": "error", "error": str(e)}