from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
from datetime import datetime
import base64
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from databases import Database
from contextlib import asynccontextmanager

# Database setup
DATABASE_URL = "sqlite:///./ai_monitoring.db"
database = Database(DATABASE_URL)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

# Database Models
class Alert(Base):
    __tablename__ = "alerts"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    type: Mapped[str] = mapped_column(String, index=True)
    time: Mapped[str] = mapped_column(String)
    details: Mapped[str] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=True)
    severity: Mapped[str] = mapped_column(String, nullable=True)

class Report(Base):
    __tablename__ = "reports"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String)
    generated_at: Mapped[str] = mapped_column(String)
    total_alerts: Mapped[int] = mapped_column(Integer)
    high_priority_alerts: Mapped[int] = mapped_column(Integer)
    summary: Mapped[str] = mapped_column(Text)
    alerts_data: Mapped[str] = mapped_column(Text)  # JSON string of alerts

# Create tables
Base.metadata.create_all(bind=engine)

# Lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await database.connect()
    yield
    # Shutdown
    await database.disconnect()

app = FastAPI(lifespan=lifespan)

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dummy database
alerts = []
reports = []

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

# Load AI models
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# AI Detection state
detection_active = False
current_session = None
previous_frame = None  # For motion detection

# Home
@app.get("/")
def home():
    return {"message": "Backend running"}

# Login
@app.post("/login")
def login(user: dict):
    if user["username"] == "admin" and user["password"] == "123":
        return {"status": "success"}
    return {"status": "fail"}

# Create alert
@app.post("/alert")
async def create_alert(data: dict):
    query = Alert.__table__.insert().values(
        type=data.get("type", "Unknown"),
        time=datetime.now().isoformat(),
        details=data.get("details", ""),
        confidence=data.get("confidence", 0.0),
        severity=data.get("severity", "Medium")
    )
    await database.execute(query)
    return {"message": "Alert stored"}

# Website change alert endpoint
@app.post("/website-alert")
async def create_website_alert(data: dict):
    query = Alert.__table__.insert().values(
        type=data.get("type", "Website Change"),
        time=data.get("timestamp", datetime.now().isoformat()),
        details=data.get("details", ""),
        confidence=data.get("confidence", 0.9),
        severity=data.get("severity", "warning")
    )
    await database.execute(query)
    return {"message": "Website change alert stored"}

# Get alerts
@app.get("/alerts")
async def get_alerts():
    query = Alert.__table__.select()
    result = await database.fetch_all(query)
    return [dict(row) for row in result]

# Generate report
@app.post("/report")
async def generate_report(data: dict = None):
    # Get all alerts from database
    query = Alert.__table__.select()
    all_alerts = await database.fetch_all(query)
    alerts_list = [dict(row) for row in all_alerts]
    
    # Simple report generation logic
    total_alerts = len(alerts_list)
    high_priority = len([a for a in alerts_list if "Multiple Faces" in a.get("type", "") or "Phone" in a.get("type", "")])
    
    import json
    report = {
        "title": "Exam Monitoring Report",
        "generated_at": datetime.now().isoformat(),
        "total_alerts": total_alerts,
        "high_priority_alerts": high_priority,
        "summary": f"Total alerts: {total_alerts}, High priority: {high_priority}",
        "alerts_data": json.dumps(alerts_list)  # Store alerts as JSON string
    }
    
    # Insert report into database
    insert_query = Report.__table__.insert().values(**report)
    report_id = await database.execute(insert_query)
    
    return {"message": "Report generated", "report_id": report_id}

# Get reports
@app.get("/reports")
async def get_reports():
    query = Report.__table__.select()
    result = await database.fetch_all(query)
    return [dict(row) for row in result]

# Get specific report
@app.get("/report/{report_id}")
async def get_report(report_id: int):
    query = Report.__table__.select().where(Report.id == report_id)
    result = await database.fetch_one(query)
    if result:
        return dict(result)
    return {"error": "Report not found"}

# AI Detection Endpoints

@app.post("/detection/start")
async def start_detection(data: dict = None):
    global detection_active, current_session
    detection_active = True
    # Get current alert count for session ID
    query = Alert.__table__.select()
    all_alerts = await database.fetch_all(query)
    session_id = len(all_alerts) + 1
    
    current_session = {
        "id": session_id,
        "start_time": datetime.now().isoformat(),
        "faces_detected": 0,
        "phones_detected": 0,
        "tab_switches": 0,
        "status": "active"
    }
    return {"message": "AI detection started", "session_id": current_session["id"]}

@app.post("/detection/process")
def process_frame(data: dict):
    if not detection_active:
        return {"error": "Detection not active"}
    
    try:
        # Decode base64 image
        image_data = data.get("image", "")
        if not image_data:
            return {"detections": []}
            
        # Remove data URL prefix if present
        if "data:image" in image_data:
            image_data = image_data.split(",")[1]
            
        image_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return {"detections": []}
        
        # Motion detection
        motion_detected = False
        global previous_frame
        
        if previous_frame is not None:
            # Calculate frame difference
            frame_diff = cv2.absdiff(previous_frame, frame)
            gray_diff = cv2.cvtColor(frame_diff, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray_diff, 25, 255, cv2.THRESH_BINARY)
            
            # Calculate motion percentage
            motion_pixels = np.sum(thresh > 0)
            total_pixels = thresh.size
            motion_percentage = (motion_pixels / total_pixels) * 100
            
            motion_detected = motion_percentage > 0.5  # More than 0.5% motion
        else:
            motion_detected = True  # First frame, assume motion
        
        # Update previous frame
        previous_frame = frame.copy()
        
        # Convert to grayscale for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply histogram equalization for better contrast
        gray = cv2.equalizeHist(gray)
        
        # Apply Gaussian blur to reduce noise
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply histogram equalization for better contrast
        gray = cv2.equalizeHist(gray)
        
        # Apply Gaussian blur to reduce noise
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Detect faces with improved parameters
        faces = face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1,  # More precise scaling
            minNeighbors=5,   # Higher threshold for accuracy
            minSize=(30, 30), # Minimum face size
            maxSize=(300, 300) # Maximum face size
        )
        
        # Detect eyes with improved parameters
        eyes = eye_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=3,
            minSize=(20, 20),
            maxSize=(100, 100)
        )
        
        detections = []
        
        # Enhanced face detection logic
        if len(faces) == 0:
            # No faces detected - possible issues
            detections.append({
                "type": "No Face Detected",
                "confidence": 0.9,
                "count": 0,
                "severity": "warning"
            })
        elif len(faces) == 1:
            # Single face - validate with eyes
            face_x, face_y, face_w, face_h = faces[0]
            face_region = gray[face_y:face_y+face_h, face_x:face_x+face_w]
            
            # Check for eyes in face region
            eyes_in_face = []
            for (ex, ey, ew, eh) in eyes:
                if (face_x < ex < face_x + face_w and 
                    face_y < ey < face_y + face_h):
                    eyes_in_face.append((ex, ey, ew, eh))
            
            confidence = min(0.95, 0.7 + (len(eyes_in_face) * 0.1))
            
            detections.append({
                "type": "Face Detected",
                "confidence": confidence,
                "count": 1,
                "eyes_detected": len(eyes_in_face),
                "severity": "success"
            })
            
        elif len(faces) > 1:
            # Multiple faces - potential cheating
            # Calculate distances between faces
            face_centers = []
            for (x, y, w, h) in faces:
                center_x = x + w/2
                center_y = y + h/2
                face_centers.append((center_x, center_y))
            
            # Check if faces are too close (same person) or different people
            min_distance = float('inf')
            for i in range(len(face_centers)):
                for j in range(i+1, len(face_centers)):
                    dist = ((face_centers[i][0] - face_centers[j][0])**2 + 
                           (face_centers[i][1] - face_centers[j][1])**2)**0.5
                    min_distance = min(min_distance, dist)
            
            # If faces are far apart, likely different people
            if min_distance > 100:  # pixels
                confidence = 0.95
                severity = "danger"
            else:
                # Could be same person, lower confidence
                confidence = 0.75
                severity = "warning"
            
            detections.append({
                "type": "Multiple Faces Detected",
                "confidence": confidence,
                "count": len(faces),
                "min_distance": min_distance,
                "severity": severity
            })
            
            # Auto-generate alert only for high confidence multiple faces
            if confidence > 0.9:
                import asyncio
                asyncio.create_task(create_alert_async({
                    "type": "Multiple Faces Detected",
                    "details": f"{len(faces)} faces detected with high confidence",
                    "confidence": confidence,
                    "severity": "danger"
                }))
        
        # Eye detection for validation
        if len(eyes) >= 2:
            detections.append({
                "type": "Eyes Detected",
                "confidence": 0.85,
                "count": len(eyes)
            })
        
        # Enhanced phone detection using multiple methods
        phone_detections = []
        
        # Method 1: Contour analysis for rectangular objects
        edges = cv2.Canny(gray, 50, 150)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 2000 < area < 50000:  # Reasonable size range for phones
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                
                # Phone-like aspect ratios (portrait or landscape)
                if 0.4 < aspect_ratio < 2.5:
                    # Additional validation: check if it has screen-like properties
                    roi = frame[y:y+h, x:x+w]
                    if roi.size > 0:
                        # Convert to HSV for color analysis
                        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                        
                        # Check for bright areas (screens often have bright spots)
                        brightness = cv2.mean(hsv)[2]
                        
                        # Check for rectangular shape using contour approximation
                        perimeter = cv2.arcLength(contour, True)
                        approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
                        
                        # Phones typically have 4 corners
                        if len(approx) >= 4 and brightness > 80:
                            phone_detections.append({
                                "x": x, "y": y, "w": w, "h": h,
                                "area": area,
                                "aspect_ratio": aspect_ratio,
                                "brightness": brightness,
                                "confidence": min(0.9, area / 20000)  # Higher confidence for larger objects
                            })
        
        # Method 2: Color-based detection (looking for screen-like colors)
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Define range for bright colors (typical of screens)
        lower_bright = np.array([0, 0, 200])
        upper_bright = np.array([180, 30, 255])
        
        bright_mask = cv2.inRange(hsv_frame, lower_bright, upper_bright)
        bright_contours, _ = cv2.findContours(bright_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in bright_contours:
            area = cv2.contourArea(contour)
            if 1000 < area < 30000:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                
                if 0.3 < aspect_ratio < 3.0:
                    phone_detections.append({
                        "x": x, "y": y, "w": w, "h": h,
                        "area": area,
                        "aspect_ratio": aspect_ratio,
                        "method": "color",
                        "confidence": 0.7
                    })
        
        # Filter and merge overlapping detections
        filtered_phones = []
        for detection in phone_detections:
            # Check for overlap with existing detections
            overlap = False
            for existing in filtered_phones:
                # Calculate IoU (Intersection over Union)
                x1 = max(detection["x"], existing["x"])
                y1 = max(detection["y"], existing["y"])
                x2 = min(detection["x"] + detection["w"], existing["x"] + existing["w"])
                y2 = min(detection["y"] + detection["h"], existing["y"] + existing["h"])
                
                if x2 > x1 and y2 > y1:
                    intersection = (x2 - x1) * (y2 - y1)
                    union = (detection["w"] * detection["h"]) + (existing["w"] * existing["h"]) - intersection
                    iou = intersection / union if union > 0 else 0
                    
                    if iou > 0.3:  # Significant overlap
                        overlap = True
                        # Keep the one with higher confidence
                        if detection["confidence"] > existing["confidence"]:
                            existing.update(detection)
                        break
            
            if not overlap:
                filtered_phones.append(detection)
        
        # Report phone detections
        if len(filtered_phones) > 0:
            # Sort by confidence
            filtered_phones.sort(key=lambda x: x["confidence"], reverse=True)
            top_detection = filtered_phones[0]
            
            detections.append({
                "type": "Phone Detected",
                "confidence": top_detection["confidence"],
                "count": len(filtered_phones),
                "area": top_detection["area"],
                "aspect_ratio": top_detection["aspect_ratio"],
                "severity": "warning"
            })
            
            # Auto-generate alert for high confidence detections
            if top_detection["confidence"] > 0.8:
                import asyncio
                asyncio.create_task(create_alert_async({
                    "type": "Phone Detected",
                    "details": f"Phone-like object detected (area: {top_detection['area']:.0f}, confidence: {top_detection['confidence']:.2f})",
                    "confidence": top_detection["confidence"],
                    "severity": "warning"
                }))
        
        # Additional behavior detections
        
        # Tab switching detection (looking for sudden changes in lighting/face position)
        tab_switch_detected = False
        if motion_detected and len(faces) == 1:
            # Check for sudden large movements
            face_x, face_y, face_w, face_h = faces[0]
            face_center_x = face_x + face_w/2
            face_center_y = face_y + face_h/2
            
            # If face is in unusual position (top/bottom of frame), might indicate tab switch
            frame_height, frame_width = gray.shape
            if face_center_y < frame_height * 0.3 or face_center_y > frame_height * 0.7:
                tab_switch_detected = True
                detections.append({
                    "type": "Possible Tab Switch",
                    "confidence": 0.75,
                    "count": 1,
                    "reason": "Face position indicates possible tab switching",
                    "severity": "warning"
                })
        
        # Screen sharing detection (looking for multiple windows/applications)
        screen_artifacts = 0
        # Look for multiple bright rectangular regions
        bright_regions = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if 5000 < area < 100000:  # Window-sized objects
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                if 1.2 < aspect_ratio < 3.0:  # Typical window aspect ratios
                    bright_regions.append((x, y, w, h))
        
        if len(bright_regions) > 2:
            detections.append({
                "type": "Multiple Windows Detected",
                "confidence": 0.8,
                "count": len(bright_regions),
                "severity": "warning"
            })
        
        # Lighting consistency check
        lighting_consistent = True
        if len(faces) == 1:
            face_x, face_y, face_w, face_h = faces[0]
            face_roi = gray[face_y:face_y+face_h, face_x:face_x+face_w]
            if face_roi.size > 0:
                face_brightness = cv2.mean(face_roi)[0]
                
                # Check background brightness
                background_roi = gray[0:int(frame_height*0.1), 0:int(frame_width*0.1)]
                if background_roi.size > 0:
                    bg_brightness = cv2.mean(background_roi)[0]
                    
                    # If face is much brighter than background, might be screen lighting
                    brightness_diff = abs(face_brightness - bg_brightness)
                    if brightness_diff > 50:
                        lighting_consistent = False
                        detections.append({
                            "type": "Inconsistent Lighting",
                            "confidence": 0.7,
                            "brightness_diff": brightness_diff,
                            "severity": "warning"
                        })
        
        return {
            "detections": detections,
            "timestamp": datetime.now().isoformat(),
            "session_active": detection_active,
            "motion_detected": motion_detected,
            "lighting_consistent": lighting_consistent
        }
        
    except Exception as e:
        return {"error": str(e), "detections": []}

@app.post("/detection/stop")
def stop_detection():
    global detection_active, current_session, previous_frame
    detection_active = False
    previous_frame = None  # Reset motion detection
    if current_session:
        current_session["end_time"] = datetime.now().isoformat()
        current_session["status"] = "completed"
    return {"message": "AI detection stopped"}

@app.get("/detection/status")
async def get_detection_status():
    # Get current alert count from database
    query = Alert.__table__.select()
    all_alerts = await database.fetch_all(query)
    return {
        "active": detection_active,
        "session": current_session,
        "alerts_count": len(all_alerts)
    }

# Exam Integration Endpoints
exam_sessions = {}  # In-memory storage for exam sessions

@app.post("/exam/register")
async def register_exam_session(session_data: dict):
    """Register an exam session for monitoring"""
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
    """Get monitoring report for a specific exam"""
    if exam_id not in exam_sessions:
        return {"error": "Exam session not found"}

    session = exam_sessions[exam_id]

    # Get alerts for this exam session
    query = Alert.__table__.select().where(
        Alert.time >= session["startTime"]
    )
    alerts = await database.fetch_all(query)
    alerts_list = [dict(row) for row in alerts]

    # Calculate statistics
    total_alerts = len(alerts_list)
    high_severity = len([a for a in alerts_list if a.get("severity") in ["danger", "high"]])

    report = {
        "examId": exam_id,
        "studentId": session["studentId"],
        "examTitle": session["examTitle"],
        "startTime": session["startTime"],
        "duration": session["duration"],
        "totalAlerts": total_alerts,
        "highSeverityAlerts": high_severity,
        "alerts": alerts_list,
        "recommendations": generate_recommendations(alerts_list)
    }

    return report

@app.post("/exam/submit")
async def submit_exam_with_monitoring(submission_data: dict):
    """Submit exam with monitoring data"""
    exam_id = submission_data.get("examId")
    monitoring_report = submission_data.get("monitoringReport")

    if exam_id in exam_sessions:
        exam_sessions[exam_id]["status"] = "completed"
        exam_sessions[exam_id]["submittedAt"] = datetime.now().isoformat()
        exam_sessions[exam_id]["monitoringReport"] = monitoring_report

    # Store submission in database (you would implement this)
    return {"message": "Exam submitted with monitoring data", "examId": exam_id}

def generate_recommendations(alerts):
    """Generate recommendations based on alerts"""
    recommendations = []

    face_alerts = len([a for a in alerts if "face" in a.get("type", "").lower()])
    phone_alerts = len([a for a in alerts if "phone" in a.get("type", "").lower()])
    tab_alerts = len([a for a in alerts if "tab" in a.get("type", "").lower()])

    if face_alerts > 5:
        recommendations.append("Multiple face detections suggest possible collaboration")
    if phone_alerts > 3:
        recommendations.append("Phone usage detected - review for external help")
    if tab_alerts > 10:
        recommendations.append("Frequent tab switching indicates potential cheating")

    if not recommendations:
        recommendations.append("No significant violations detected")

    return recommendations

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)