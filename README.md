# 🎓 AI-Based Malpractice Detection System for Online Exams

An intelligent online proctoring system that uses Artificial Intelligence and Computer Vision techniques to monitor candidates during online examinations, detect suspicious activities, generate real-time alerts, and produce examination reports.

---

## 📌 Overview

With the rapid growth of online education and remote assessments, ensuring exam integrity has become a major challenge. Traditional invigilation methods are difficult to scale and often require significant human effort.

The AI-Based Malpractice Detection System automates candidate monitoring by detecting suspicious behaviors and generating alerts in real time, helping institutions conduct fair and transparent online examinations.

---

## 🚀 Features

### 👨‍🎓 Candidate Monitoring
- Secure login system
- Real-time candidate monitoring
- Continuous activity tracking
- User-friendly dashboard

### 🤖 AI-Based Detection
- Face presence monitoring
- Multiple face detection
- Gaze deviation detection
- Suspicious activity detection
- Rule-based malpractice analysis

### 🚨 Alert Management
- Real-time alert generation
- Severity-based classification
- Dynamic alert dashboard
- Alert history tracking

### 📊 Reporting System
- Examination session reports
- Alert summaries
- Candidate activity logs
- Post-exam analysis

### 👨‍💼 Admin Dashboard
- Live monitoring interface
- Alert visualization
- Report management
- Candidate status tracking

---

## 🏗️ System Architecture

```text
+------------------+
|    Frontend      |
| HTML • CSS • JS  |
+--------+---------+
         |
         v
+------------------+
| FastAPI Backend  |
+--------+---------+
         |
         v
+------------------+
| AI Detection     |
| OpenCV + Rules   |
+--------+---------+
         |
         v
+------------------+
| Database Layer   |
| SQLite / MySQL   |
+------------------+
```

---

## 🔄 Workflow

1. Candidate logs into the examination portal.
2. Monitoring session begins.
3. Camera feed is continuously analyzed.
4. AI detection module checks for suspicious behavior.
5. Alerts are generated when violations occur.
6. Alerts are displayed on the admin dashboard.
7. Reports are generated after exam completion.

---

## 🛠️ Technology Stack

### Frontend
- HTML5
- CSS3
- JavaScript

### Backend
- FastAPI
- Python

### AI & Computer Vision
- OpenCV
- NumPy

### Database
- SQLite
- MySQL (Future Scope)

### Tools
- VS Code
- Git & GitHub
- MS Planner

---

## 📂 Project Structure

```text
AI-Based-Malpractice-Detection-System/
│
├── frontend/
│   ├── login.html
│   ├── dashboard.html
│   ├── alerts.html
│   ├── reports.html
│   ├── css/
│   └── js/
│
├── backend/
│   ├── main.py
│   ├── routes/
│   ├── models/
│   └── services/
│
├── ai/
│   ├── detection.py
│   ├── monitoring.py
│   └── alert_engine.py
│
├── database/
│   └── database.db
│
├── screenshots/
│
├── requirements.txt
│
└── README.md
```

---

## 🎯 Objectives

- Develop an AI-powered online exam monitoring system.
- Detect suspicious activities automatically.
- Generate real-time alerts for administrators.
- Produce detailed examination reports.
- Improve fairness and transparency in online assessments.
- Reduce dependency on manual invigilation.

---

## 📈 Results

✅ Functional prototype successfully developed

✅ Real-time monitoring workflow implemented

✅ Alert generation system validated

✅ Reporting module integrated

✅ Dashboard-based administration supported

✅ Scalable architecture for future expansion

---

## ⚠️ Challenges Faced

- Real-time processing optimization
- Integration of AI detection modules
- Browser and camera permission handling
- Frontend-backend synchronization
- Testing with realistic examination scenarios

---

## 🔮 Future Scope

- Deep Learning-based cheating detection
- Eye tracking using MediaPipe
- Mobile phone detection
- Voice activity monitoring
- Face recognition authentication
- Email and SMS notifications
- MongoDB integration
- Cloud deployment
- Multi-user scalability improvements

---

## 📸 Screenshots

### Login Page
![Login](screenshots/login.png)

### Monitoring Dashboard
![Dashboard](screenshots/dashboard.png)

### Alerts Panel
![Alerts](screenshots/alerts.png)

### Reports Module
![Reports](screenshots/reports.png)

---

## 💻 Installation

### Clone Repository

```bash
git clone https://github.com/your-username/AI-Based-Malpractice-Detection-System.git
cd AI-Based-Malpractice-Detection-System
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux/Mac

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Backend

```bash
uvicorn main:app --reload
```

### Open Frontend

Open:

```text
frontend/login.html
```

in your browser.

---

## 👥 Team Members

### K. Chinni Krishna
RA2311026010613

### P. Harshavardhan
RA2311026010612

### K. Parthasarathi
RA2311026010617

**B.Tech CSE (AIML)**  
**SRM Institute of Science and Technology**

---

## 📚 References

- OpenCV Documentation
- FastAPI Documentation
- MongoDB Documentation
- IEEE Research Papers on AI Proctoring
- Machine Learning Research Papers
- Software Engineering and Project Management Course Materials

---

## ⭐ Project Status

**Current Status:** Prototype + Backend Integration Completed

**Next Phase:** AI Model Integration & Cloud Deployment

---

## 📄 License

This project is developed for educational and research purposes.

---

### 🌟 If you found this project useful, consider giving it a star!
