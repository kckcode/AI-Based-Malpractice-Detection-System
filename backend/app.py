from flask import Flask, request, jsonify, Response, session, redirect
import sqlite3
import os
import sys

# Add root directory to path to import ai_module
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from ai_module.proctor import ProctoringSession

# Setup Flask app to serve static files from frontend directory
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
app.secret_key = 'super_secret_exam_key'
DB_PATH = os.path.join(BASE_DIR, "database", "proctor_system.db")

# Store active proctoring sessions
active_sessions = {}

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ---- ROUTES FOR HTML PAGES ----
@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/exam')
def exam():
    if 'user' not in session or session['role'] != 'student':
        return redirect('/')
    return app.send_static_file('exam.html')

@app.route('/admin')
def admin():
    if 'user' not in session or session['role'] != 'admin':
        return redirect('/')
    return app.send_static_file('admin.html')


# ---- API ENDPOINTS ----

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password)).fetchone()
    
    if user:
        session['user'] = user['email']
        session['role'] = user['role']
        print(f"[AUTH] Login successful: {email} ({user['role']})")
        
        # Log successful login
        conn.execute("INSERT INTO logs (user_email, log_type, message) VALUES (?, ?, ?)",
                     (user['email'], 'SYSTEM', 'User logged in'))
        conn.commit()
        conn.close()
        
        return jsonify({"success": True, "role": user['role']})
    else:
        print(f"[AUTH] Login failed for: {email}")
        conn.close()
        return jsonify({"success": False, "message": "Invalid credentials"})

@app.route('/api/logout', methods=['POST'])
def logout():
    if 'user' in session:
        # End AI proctoring session if active
        user_email = session['user']
        if user_email in active_sessions:
            del active_sessions[user_email]
    
    session.clear()
    return jsonify({"success": True})

@app.route('/api/questions', methods=['GET'])
def get_questions():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    conn = get_db()
    questions = conn.execute("SELECT id, text, option_a, option_b, option_c, option_d FROM questions").fetchall()
    conn.close()
    
    # Convert rows to dicts
    q_list = [dict(q) for q in questions]
    return jsonify({"questions": q_list})

@app.route('/api/submit', methods=['POST'])
def submit_exam():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    user_email = session['user']
    data = request.json
    answers = data.get('answers', {})
    
    # Calculate score
    conn = get_db()
    questions = conn.execute("SELECT id, answer FROM questions").fetchall()
    
    score = 0
    total = len(questions)
    for q in questions:
        q_id = str(q['id'])
        if q_id in answers and answers[q_id] == q['answer']:
            score += 1
            
    # Log submission
    conn.execute("INSERT INTO logs (user_email, log_type, message) VALUES (?, ?, ?)",
                 (user_email, 'EXAM_SUBMIT', f'Submitted exam. Score: {score}/{total}'))
    conn.commit()
    conn.close()
    
    print(f"[EXAM] {user_email} submitted exam. Score: {score}/{total}")
    
    # End AI proctoring session if active
    if user_email in active_sessions:
        del active_sessions[user_email]
        
    return jsonify({"success": True, "score": score, "total": total})

@app.route('/api/admin/logs', methods=['GET'])
def get_logs():
    if 'user' not in session or session['role'] != 'admin':
        return jsonify({"error": "Unauthorized"}), 401
        
    conn = get_db()
    logs = conn.execute("SELECT * FROM logs ORDER BY timestamp DESC LIMIT 50").fetchall()
    alerts = conn.execute("SELECT * FROM ai_alerts ORDER BY timestamp DESC LIMIT 50").fetchall()
    conn.close()
    
    return jsonify({
        "logs": [dict(l) for l in logs],
        "alerts": [dict(a) for a in alerts]
    })


# ---- AI PROCTORING VIDEO FEED ----

def generate_frames(user_email):
    # Create a new session if not exists
    if user_email not in active_sessions:
        active_sessions[user_email] = ProctoringSession(user_email)
        
    proctor = active_sessions[user_email]
    
    while True:
        # Check if user still active
        if user_email not in active_sessions:
            break
            
        frame = proctor.get_frame()
        if frame is None:
            continue
            
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/video_feed')
def video_feed():
    if 'user' not in session or session['role'] != 'student':
        return "Unauthorized", 401
        
    return Response(generate_frames(session['user']),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(debug=True, threaded=True)
