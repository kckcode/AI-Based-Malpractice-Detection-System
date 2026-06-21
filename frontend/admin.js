async function fetchLogs() {
    try {
        const response = await fetch('/api/admin/logs');
        if (response.status === 401) {
            window.location.href = '/';
            return;
        }
        
        const data = await response.json();
        
        // Populate alerts
        const alertsBody = document.getElementById('alerts-body');
        alertsBody.innerHTML = '';
        if (data.alerts.length === 0) {
            alertsBody.innerHTML = '<tr><td colspan="4">No alerts found.</td></tr>';
        } else {
            data.alerts.forEach(alert => {
                const tr = document.createElement('tr');
                tr.className = 'alert-row';
                tr.innerHTML = `
                    <td>${alert.id}</td>
                    <td>${alert.user_email}</td>
                    <td><strong>${alert.alert_type}</strong></td>
                    <td>${alert.timestamp}</td>
                `;
                alertsBody.appendChild(tr);
            });
        }
        
        // Populate logs
        const logsBody = document.getElementById('logs-body');
        logsBody.innerHTML = '';
        if (data.logs.length === 0) {
            logsBody.innerHTML = '<tr><td colspan="5">No logs found.</td></tr>';
        } else {
            data.logs.forEach(log => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${log.id}</td>
                    <td>${log.user_email}</td>
                    <td>${log.log_type}</td>
                    <td>${log.message}</td>
                    <td>${log.timestamp}</td>
                `;
                logsBody.appendChild(tr);
            });
        }
        
    } catch (err) {
        console.error("Error fetching logs", err);
    }
}

async function logout() {
    await fetch('/api/logout', { method: 'POST' });
    window.location.href = '/';
}

// Fetch logs on load and every 5 seconds
window.onload = () => {
    fetchLogs();
    setInterval(fetchLogs, 5000);
};
