from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from datetime import datetime
from sqlalchemy import create_engine
from databases import Database
from contextlib import asynccontextmanager
import os
import sys

# Setup paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from database.models import Base, Alert, Report
from ai_module.proctor import ProctorEngine

# We will put the sqlite db in the database folder
os.makedirs(os.path.join(BASE_DIR, "database"), exist_ok=True)
DATABASE_URL = "sqlite:///./database/proctor_system.db"
database = Database(DATABASE_URL)
engine = create_engine(DATABASE_URL)

Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    yield
    await database.disconnect()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
# Make sure frontend dir exists
os.makedirs(FRONTEND_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

proctor_engine = ProctorEngine()
detection_active = False
current_session = None
exam_sessions = {}

# Async helper function for creating alerts
async def create_alert_async(data: dict):
    query = Alert.__table__.insert().values(
        type=data.get("type", "Unknown"),
        time=datetime.now().isoformat(),
        details=data.get("details", ""),
        confidence=data.get("confidence", 0.0),
        severity=data.get("severity", "Medium")
    )
    await database.execute(query)

@app.get("/")
def serve_index():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend index.html not found"}

@app.get("/admin")
def serve_admin():
    return FileResponse(os.path.join(FRONTEND_DIR, "admin.html"))

@app.get("/exam")
def serve_exam():
    return FileResponse(os.path.join(FRONTEND_DIR, "exam.html"))

@app.get("/{filename}")
def serve_root_files(filename: str):
    file_path = os.path.join(FRONTEND_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    return {"error": "File not found"}, 404

# API Endpoints
@app.post("/login")
def login(user: dict):
    if user.get("username") == "admin" and user.get("password") == "123":
        return {"status": "success"}
    return {"status": "fail"}

@app.post("/alert")
async def create_alert(data: dict):
    await create_alert_async(data)
    return {"message": "Alert stored"}

@app.get("/alerts")
async def get_alerts():
    query = Alert.__table__.select()
    result = await database.fetch_all(query)
    return [dict(row) for row in result]

@app.post("/detection/start")
async def start_detection(data: dict = None):
    global detection_active, current_session
    detection_active = True
    query = Alert.__table__.select()
    all_alerts = await database.fetch_all(query)
    session_id = len(all_alerts) + 1
    
    current_session = {
        "id": session_id,
        "start_time": datetime.now().isoformat(),
        "status": "active"
    }
    return {"message": "AI detection started", "session_id": current_session["id"]}

@app.post("/detection/process")
def process_frame(data: dict):
    global detection_active
    if not detection_active:
        return {"error": "Detection not active"}
    
    image_data = data.get("image", "")
    return proctor_engine.process_frame(image_data, create_alert_async)

@app.post("/detection/stop")
def stop_detection():
    global detection_active, current_session
    detection_active = False
    if current_session:
        current_session["end_time"] = datetime.now().isoformat()
        current_session["status"] = "completed"
    return {"message": "AI detection stopped"}

@app.get("/detection/status")
async def get_detection_status():
    query = Alert.__table__.select()
    all_alerts = await database.fetch_all(query)
    return {
        "active": detection_active,
        "session": current_session,
        "alerts_count": len(all_alerts)
    }

@app.post("/exam/register")
async def register_exam_session(session_data: dict):
    exam_id = session_data.get("examId")
    if not exam_id:
        return {"error": "Exam ID required"}
    exam_sessions[exam_id] = {
        "examId": exam_id,
        "studentId": session_data.get("studentId"),
        "examTitle": session_data.get("examTitle"),
        "startTime": session_data.get("startTime"),
        "duration": session_data.get("duration", 60),
        "status": "active",
        "alerts": []
    }
    return {"message": "Exam session registered", "examId": exam_id}

@app.get("/exam/report/{exam_id}")
async def get_exam_report(exam_id: str):
    if exam_id not in exam_sessions:
        return {"error": "Exam session not found"}
    session = exam_sessions[exam_id]
    query = Alert.__table__.select().where(Alert.time >= session["startTime"])
    alerts = await database.fetch_all(query)
    alerts_list = [dict(row) for row in alerts]
    
    return {
        "examId": exam_id,
        "studentId": session["studentId"],
        "examTitle": session["examTitle"],
        "startTime": session["startTime"],
        "duration": session["duration"],
        "totalAlerts": len(alerts_list),
        "alerts": alerts_list
    }

@app.post("/exam/submit")
async def submit_exam_with_monitoring(submission_data: dict):
    exam_id = submission_data.get("examId")
    if exam_id in exam_sessions:
        exam_sessions[exam_id]["status"] = "completed"
    return {"message": "Exam submitted"}
