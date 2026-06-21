async function login() {
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const errorMsg = document.getElementById('error-msg');
    
    if (!email || !password) {
        errorMsg.innerText = "Please enter both email and password.";
        return;
    }

    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (data.success) {
            if (data.role === 'admin') {
                window.location.href = '/admin';
            } else {
                window.location.href = '/exam';
            }
        } else {
            errorMsg.innerText = data.message || "Login failed.";
        }
    } catch (err) {
        console.error(err);
        errorMsg.innerText = "Error connecting to server.";
    }
}
