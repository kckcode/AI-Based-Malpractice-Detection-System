// Exam Portal Integration Script
class ExamProctorIntegration {
    constructor(monitoringUrl = 'http://localhost:8000') {
        this.monitoringUrl = monitoringUrl;
        this.monitoringWindow = null;
        this.examId = this.generateExamId();
        this.studentId = this.getStudentId();
    }

    // Initialize monitoring when exam starts
    async initializeMonitoring() {
        try {
            // Check if monitoring system is available
            const status = await this.checkMonitoringStatus();

            if (!status.active) {
                // Open monitoring in new window
                this.openMonitoringWindow();

                // Wait for monitoring to start
                await this.waitForMonitoringStart();

                // Register this exam session
                await this.registerExamSession();
            }

            // Start periodic health checks
            this.startHealthChecks();

            return true;
        } catch (error) {
            console.error('Failed to initialize monitoring:', error);
            alert('AI Proctoring system is required for this exam. Please ensure it is running.');
            return false;
        }
    }

    // Open monitoring system in new window
    openMonitoringWindow() {
        const features = 'width=1200,height=800,scrollbars=yes,resizable=yes';
        this.monitoringWindow = window.open(
            'ai_monitoring_system.html',
            'exam_monitoring',
            features
        );

        if (!this.monitoringWindow) {
            alert('Please allow popups for this site to enable AI monitoring.');
        }
    }

    // Check monitoring system status
    async checkMonitoringStatus() {
        const response = await fetch(`${this.monitoringUrl}/detection/status`);
        return await response.json();
    }

    // Wait for monitoring to start
    async waitForMonitoringStart(timeout = 30000) {
        const startTime = Date.now();

        while (Date.now() - startTime < timeout) {
            const status = await this.checkMonitoringStatus();
            if (status.active) {
                return true;
            }
            await new Promise(resolve => setTimeout(resolve, 1000));
        }

        throw new Error('Monitoring system did not start within timeout');
    }

    // Register exam session with monitoring system
    async registerExamSession() {
        const sessionData = {
            examId: this.examId,
            studentId: this.studentId,
            examTitle: document.title,
            startTime: new Date().toISOString(),
            duration: this.getExamDuration()
        };

        await fetch(`${this.monitoringUrl}/exam/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(sessionData)
        });
    }

    // Periodic health checks
    startHealthChecks() {
        setInterval(async () => {
            try {
                const status = await this.checkMonitoringStatus();

                if (!status.active) {
                    this.handleMonitoringDisconnected();
                }

                // Check if monitoring window is still open
                if (this.monitoringWindow && this.monitoringWindow.closed) {
                    this.handleMonitoringWindowClosed();
                }

            } catch (error) {
                console.error('Health check failed:', error);
            }
        }, 10000); // Check every 10 seconds
    }

    // Handle monitoring disconnection
    handleMonitoringDisconnected() {
        alert('AI Monitoring system disconnected! Please restart monitoring.');
        this.openMonitoringWindow();
    }

    // Handle monitoring window closed
    handleMonitoringWindowClosed() {
        alert('Monitoring window was closed! Please keep it open during the exam.');
        this.openMonitoringWindow();
    }

    // Submit exam with monitoring report
    async submitExam(examData) {
        try {
            // Get final monitoring report
            const monitoringReport = await this.getMonitoringReport();

            // Submit exam with monitoring data
            const submissionData = {
                ...examData,
                monitoringReport: monitoringReport,
                examId: this.examId,
                studentId: this.studentId
            };

            // Submit to exam server
            await this.submitToExamServer(submissionData);

            // Stop monitoring
            await this.stopMonitoring();

            return true;
        } catch (error) {
            console.error('Exam submission failed:', error);
            return false;
        }
    }

    // Get monitoring report
    async getMonitoringReport() {
        const response = await fetch(`${this.monitoringUrl}/exam/report/${this.examId}`);
        return await response.json();
    }

    // Stop monitoring
    async stopMonitoring() {
        await fetch(`${this.monitoringUrl}/detection/stop`, { method: 'POST' });
        if (this.monitoringWindow && !this.monitoringWindow.closed) {
            this.monitoringWindow.close();
        }
    }

    // Utility methods
    generateExamId() {
        return 'exam_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    getStudentId() {
        // Get from URL params, session, or user input
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get('studentId') || 'anonymous_' + Date.now();
    }

    getExamDuration() {
        // Extract from page content or meta tags
        return 120; // minutes
    }

    async submitToExamServer(data) {
        // Implement actual exam submission logic
        console.log('Submitting exam with monitoring data:', data);
        return { success: true, submissionId: 'sub_' + Date.now() };
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', async () => {
    const proctor = new ExamProctorIntegration();

    // Initialize monitoring before allowing exam to start
    const monitoringReady = await proctor.initializeMonitoring();

    if (monitoringReady) {
        console.log('AI Proctoring initialized successfully');
        // Enable exam start button
        document.getElementById('startExamBtn').disabled = false;
    } else {
        console.error('Failed to initialize AI proctoring');
        // Disable exam functionality
        document.getElementById('startExamBtn').disabled = true;
    }

    // Handle exam submission
    document.getElementById('submitExamBtn').addEventListener('click', async () => {
        const examData = { /* collect exam answers */ };
        await proctor.submitExam(examData);
    });
});