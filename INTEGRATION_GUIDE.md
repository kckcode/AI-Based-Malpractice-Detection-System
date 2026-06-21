# AI Proctoring Integration Guide

## Integration Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Exam Platform │───▶│  AI Monitoring   │───▶│   Admin Dashboard│
│   (Your System) │    │   System         │    │   (Reports)      │
│                 │    │                  │    │                 │
│ • Student Login │    │ • Face Detection │    │ • Live Alerts   │
│ • Exam Content  │    │ • Phone Detection│    │ • Statistics    │
│ • Timer         │    │ • Tab Monitoring │    │ • Reports       │
│ • Submission    │    │ • Session Mgmt   │    │ • Analytics     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Integration Methods

### Method 1: Side-by-Side Monitoring (Current Implementation)

**How it works:**
1. Student opens exam in one tab/window
2. Student opens monitoring system in another tab/window
3. AI monitoring runs alongside the exam
4. Violations are detected and reported in real-time

**Implementation:**
```html
<!-- In your exam page -->
<script>
    // Check monitoring status
    function verifyMonitoring() {
        fetch('http://localhost:8000/detection/status')
            .then(response => response.json())
            .then(data => {
                if (!data.active) {
                    // Open monitoring window
                    window.open('ai_monitoring_system.html', '_blank');
                }
            });
    }

    // Call when exam starts
    verifyMonitoring();
</script>
```

### Method 2: Embedded Integration

**How it works:**
1. Embed monitoring interface directly in exam page
2. Single-window experience for students
3. Seamless integration with exam flow

**Implementation:**
```html
<!-- Embed in exam page -->
<iframe src="ai_monitoring_system.html?embedded=true"
        width="300" height="200"
        style="position: fixed; top: 10px; right: 10px;">
</iframe>
```

### Method 3: API-Only Integration

**How it works:**
1. Exam platform calls monitoring APIs
2. No UI components from monitoring system
3. Custom integration with existing interface

**Implementation:**
```javascript
// In your exam system
class ProctoringService {
    constructor(apiUrl = 'http://localhost:8000') {
        this.apiUrl = apiUrl;
    }

    async startMonitoring(studentId, examId) {
        // Register exam session
        await fetch(`${this.apiUrl}/exam/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                examId: examId,
                studentId: studentId,
                examTitle: 'Your Exam Title'
            })
        });

        // Start detection
        await fetch(`${this.apiUrl}/detection/start`, {
            method: 'POST'
        });
    }

    async getMonitoringStatus() {
        const response = await fetch(`${this.apiUrl}/detection/status`);
        return await response.json();
    }

    async submitWithMonitoring(examData) {
        // Get monitoring report
        const report = await this.getMonitoringReport(examData.examId);

        // Submit with monitoring data
        return await fetch('/your-exam-api/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                ...examData,
                proctoringReport: report
            })
        });
    }
}
```

## Step-by-Step Integration Process

### Phase 1: Basic Integration
1. **Deploy Monitoring System**
   ```bash
   # Start the AI monitoring backend
   python main.py
   ```

2. **Add Integration Script**
   ```html
   <!-- Add to your exam pages -->
   <script src="exam_integration.js"></script>
   ```

3. **Initialize Monitoring**
   ```javascript
   const proctor = new ExamProctorIntegration();
   await proctor.initializeMonitoring();
   ```

### Phase 2: Enhanced Integration
1. **Student Registration**
   - Register students with monitoring system
   - Link exam sessions to student IDs

2. **Real-time Sync**
   - Sync exam timer with monitoring session
   - Auto-submit monitoring data on exam completion

3. **Admin Dashboard Integration**
   - Embed monitoring stats in your admin panel
   - Pull violation reports automatically

### Phase 3: Advanced Features
1. **Multi-Student Monitoring**
   - Monitor multiple students simultaneously
   - Bulk violation detection and reporting

2. **Automated Actions**
   - Auto-pause exam on critical violations
   - Send alerts to instructors in real-time

3. **Analytics Integration**
   - Historical violation patterns
   - Risk scoring for students
   - Performance analytics

## API Reference

### Exam Session Management
```
POST /exam/register
- Register a new exam session for monitoring

GET /exam/report/{exam_id}
- Get monitoring report for specific exam

POST /exam/submit
- Submit exam with monitoring data
```

### Monitoring Control
```
POST /detection/start
- Start AI monitoring session

POST /detection/stop
- Stop monitoring session

GET /detection/status
- Get current monitoring status
```

### Alert Management
```
POST /alert
- Create manual alert

GET /alerts
- Get all alerts

POST /report
- Generate monitoring report

GET /reports
- List all reports
```

## Security Considerations

### Data Privacy
- Student video data is processed locally
- No cloud storage of sensitive information
- Configurable data retention policies

### Access Control
- Secure API endpoints with authentication
- Role-based access for admins/students
- Audit logging for all monitoring activities

### Network Security
- HTTPS required for production
- API rate limiting
- CORS configuration for cross-origin access

## Deployment Options

### Option 1: Local Network
- Deploy on exam center network
- Direct access for all exam machines
- No internet dependency

### Option 2: Cloud Integration
- Deploy monitoring service in cloud
- Secure API access from exam platforms
- Centralized monitoring dashboard

### Option 3: Hybrid Approach
- Local processing for video analysis
- Cloud storage for reports and analytics
- Best of both worlds

## Testing Checklist

- [ ] Monitoring system starts successfully
- [ ] Camera access works without issues
- [ ] Face detection accuracy verified
- [ ] Tab switching detection working
- [ ] Alert generation and storage confirmed
- [ ] Report generation functional
- [ ] Integration with exam platform tested
- [ ] Admin dashboard accessible
- [ ] Student experience validated

## Support and Maintenance

### Monitoring
- Regular updates to AI detection models
- Performance monitoring and optimization
- Security updates and patches

### Integration Support
- API documentation and examples
- Integration testing assistance
- Troubleshooting guides

### Training
- Admin training for monitoring system
- Instructor training for violation review
- Student guidelines for exam procedures