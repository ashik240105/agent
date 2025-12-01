from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio
import time

# ============================================
# ------------- ENV + CLIENT SETUP ----------
# ============================================
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI(title="Enterprise AI Multi-Agent System")

# ---- CORS FIX ----
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# ---------------- STATIC FILES ----------------
# ============================================
if not os.path.exists("static"):
    os.makedirs("static")  # create static folder if it doesn't exist

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/favicon.ico")
def favicon():
    path = os.path.join("static", "favicon.ico")
    if os.path.exists(path):
        return FileResponse(path)
    return {"message": "No favicon found"}

# ============================================
# ----------- SESSION MEMORY SYSTEM ----------
# ============================================
class SessionMemory:
    memory = {}

    @classmethod
    def get(cls, key, default=None):
        return cls.memory.get(key, default)

    @classmethod
    def set(cls, key, value):
        cls.memory[key] = value

# ============================================
# ------------------ MODELS -------------------
# ============================================
class Message(BaseModel):
    text: str
    session_id: str = "default"

# ============================================
# ----------------- TOOLS ---------------------
# ============================================
def simple_search_tool(query: str):
    return f"Search Results for '{query}' → (mock result)"

def code_execution_tool(code: str):
    return f"Code Executed (mock): {code}"

# ============================================
# -------- MULTI-AGENT IMPLEMENTATION --------
# ============================================

async def llm_agent(user_input: str):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a business assistant LLM agent."},
            {"role": "user", "content": user_input}
        ]
    )
    return response.choices[0].message.content

async def search_agent(user_input: str):
    if "search" in user_input.lower():
        q = user_input.replace("search", "").strip()
        return simple_search_tool(q)
    return None

async def workflow_analysis_agent(user_input: str):
    if "analyze" in user_input.lower():
        return f"Workflow Analysis Result → Task breakdown for: {user_input}"
    return None

async def run_parallel_agents(user_input: str):
    results = await asyncio.gather(
        llm_agent(user_input),
        search_agent(user_input),
        workflow_analysis_agent(user_input)
    )
    return [r for r in results if r]

def generate_long_report(session_id: str):
    time.sleep(7)
    SessionMemory.set(f"{session_id}_report", "Report Ready: Business KPI Summary")

# ============================================
# ------------------ ROUTES -------------------
# ============================================

@app.get("/")
def home():
    return {"message": "Enterprise AI Multi-Agent System Running"}

@app.post("/chat")
async def chat(msg: Message, background_tasks: BackgroundTasks):
    user_input = msg.text
    session_id = msg.session_id

    SessionMemory.set(f"{session_id}_last_query", user_input)

    if "make report" in user_input.lower():
        background_tasks.add_task(generate_long_report, session_id)
        return {"reply": "Report generation started… use /report to check result."}

    agent_outputs = await run_parallel_agents(user_input)
    combined_reply = "\n\n".join(agent_outputs)

    context = SessionMemory.get(f"{session_id}_context", "")
    new_context = (context + "\nUser: " + user_input + "\nAgent: " + combined_reply)[-1500:]
    SessionMemory.set(f"{session_id}_context", new_context)

    return {
        "reply": combined_reply,
        "session_memory_summary": f"Context length: {len(new_context)} chars"
    }

@app.get("/report")
def get_report(session_id: str = "default"):
    result = SessionMemory.get(f"{session_id}_report", "Not Ready")
    return {"report": result}
