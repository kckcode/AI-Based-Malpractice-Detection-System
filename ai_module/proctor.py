import cv2
import numpy as np
import base64
from datetime import datetime
import asyncio
import os

# Ensure cascades are loaded
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

class ProctorEngine:
    def __init__(self):
        self.previous_frame = None

    def process_frame(self, image_data: str, alert_callback=None):
        try:
            if not image_data:
                return {"detections": []}
                
            if "data:image" in image_data:
                image_data = image_data.split(",")[1]
                
            image_bytes = base64.b64decode(image_data)
            nparr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return {"detections": []}

            motion_detected = False
            
            if self.previous_frame is not None:
                frame_diff = cv2.absdiff(self.previous_frame, frame)
                gray_diff = cv2.cvtColor(frame_diff, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray_diff, 25, 255, cv2.THRESH_BINARY)
                motion_pixels = np.sum(thresh > 0)
                total_pixels = thresh.size
                motion_percentage = (motion_pixels / total_pixels) * 100
                motion_detected = motion_percentage > 0.5
            else:
                motion_detected = True
                
            self.previous_frame = frame.copy()
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)
            gray = cv2.GaussianBlur(gray, (5, 5), 0)
            gray = cv2.equalizeHist(gray)
            gray = cv2.GaussianBlur(gray, (5, 5), 0)
            
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30), maxSize=(300, 300))
            eyes = eye_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(20, 20), maxSize=(100, 100))
            
            detections = []
            
            if len(faces) == 0:
                detections.append({"type": "No Face Detected", "confidence": 0.9, "count": 0, "severity": "warning"})
            elif len(faces) == 1:
                face_x, face_y, face_w, face_h = faces[0]
                eyes_in_face = []
                for (ex, ey, ew, eh) in eyes:
                    if face_x < ex < face_x + face_w and face_y < ey < face_y + face_h:
                        eyes_in_face.append((ex, ey, ew, eh))
                confidence = min(0.95, 0.7 + (len(eyes_in_face) * 0.1))
                detections.append({"type": "Face Detected", "confidence": confidence, "count": 1, "eyes_detected": len(eyes_in_face), "severity": "success"})
            elif len(faces) > 1:
                face_centers = [(x + w/2, y + h/2) for (x, y, w, h) in faces]
                min_distance = float('inf')
                for i in range(len(face_centers)):
                    for j in range(i+1, len(face_centers)):
                        dist = ((face_centers[i][0] - face_centers[j][0])**2 + (face_centers[i][1] - face_centers[j][1])**2)**0.5
                        min_distance = min(min_distance, dist)
                if min_distance > 100:
                    confidence = 0.95
                    severity = "danger"
                else:
                    confidence = 0.75
                    severity = "warning"
                detections.append({"type": "Multiple Faces Detected", "confidence": confidence, "count": len(faces), "min_distance": min_distance, "severity": severity})
                
                if confidence > 0.9 and alert_callback:
                    asyncio.create_task(alert_callback({
                        "type": "Multiple Faces Detected",
                        "details": f"{len(faces)} faces detected with high confidence",
                        "confidence": confidence,
                        "severity": "danger"
                    }))
            
            if len(eyes) >= 2:
                detections.append({"type": "Eyes Detected", "confidence": 0.85, "count": len(eyes)})
            
            # Phone detection contours
            edges = cv2.Canny(gray, 50, 150)
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
            edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            phone_detections = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if 2000 < area < 50000:
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = float(w) / h
                    if 0.4 < aspect_ratio < 2.5:
                        roi = frame[y:y+h, x:x+w]
                        if roi.size > 0:
                            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                            brightness = cv2.mean(hsv)[2]
                            perimeter = cv2.arcLength(contour, True)
                            approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
                            if len(approx) >= 4 and brightness > 80:
                                phone_detections.append({
                                    "x": x, "y": y, "w": w, "h": h,
                                    "area": area, "aspect_ratio": aspect_ratio,
                                    "brightness": brightness, "confidence": min(0.9, area / 20000)
                                })
                                
            if len(phone_detections) > 0:
                phone_detections.sort(key=lambda x: x["confidence"], reverse=True)
                top_detection = phone_detections[0]
                detections.append({"type": "Phone Detected", "confidence": top_detection["confidence"], "count": len(phone_detections), "area": top_detection["area"], "aspect_ratio": top_detection["aspect_ratio"], "severity": "warning"})
                if top_detection["confidence"] > 0.8 and alert_callback:
                    asyncio.create_task(alert_callback({
                        "type": "Phone Detected", "details": f"Phone-like object detected", "confidence": top_detection["confidence"], "severity": "warning"
                    }))

            # Tab switching (face position)
            tab_switch_detected = False
            if motion_detected and len(faces) == 1:
                face_x, face_y, face_w, face_h = faces[0]
                face_center_y = face_y + face_h/2
                frame_height, frame_width = gray.shape
                if face_center_y < frame_height * 0.3 or face_center_y > frame_height * 0.7:
                    tab_switch_detected = True
                    detections.append({"type": "Possible Tab Switch", "confidence": 0.75, "count": 1, "reason": "Face position indicates possible tab switching", "severity": "warning"})

            return {
                "detections": detections,
                "timestamp": datetime.now().isoformat(),
                "motion_detected": motion_detected
            }
        except Exception as e:
            print("Error in proctor.py:", e)
            return {"error": str(e), "detections": []}
