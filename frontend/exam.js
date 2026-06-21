let timeLeft = 600; // 10 minutes
let timerInterval;

async function fetchQuestions() {
    try {
        const response = await fetch('/api/questions');
        if (response.status === 401) {
            window.location.href = '/';
            return;
        }
        
        const data = await response.json();
        const container = document.getElementById('questions-container');
        container.innerHTML = '';
        
        data.questions.forEach((q, index) => {
            const qBlock = document.createElement('div');
            qBlock.className = 'question-block';
            
            qBlock.innerHTML = `
                <p><strong>Q${index + 1}: ${q.text}</strong></p>
                <div class="options">
                    <label><input type="radio" name="q_${q.id}" value="A"> A) ${q.option_a}</label><br>
                    <label><input type="radio" name="q_${q.id}" value="B"> B) ${q.option_b}</label><br>
                    <label><input type="radio" name="q_${q.id}" value="C"> C) ${q.option_c}</label><br>
                    <label><input type="radio" name="q_${q.id}" value="D"> D) ${q.option_d}</label>
                </div>
            `;
            container.appendChild(qBlock);
        });
        
        document.getElementById('submit-btn').style.display = 'inline-block';
        startTimer();
    } catch (err) {
        console.error(err);
        document.getElementById('questions-container').innerHTML = '<p style="color:red">Failed to load questions.</p>';
    }
}

function startTimer() {
    const timerDisplay = document.getElementById('timer');
    timerInterval = setInterval(() => {
        timeLeft--;
        let m = Math.floor(timeLeft / 60);
        let s = timeLeft % 60;
        timerDisplay.innerText = `${m}:${s < 10 ? '0' : ''}${s}`;
        
        if (timeLeft <= 0) {
            clearInterval(timerInterval);
            alert("Time's up! Auto-submitting exam.");
            submitExam();
        }
    }, 1000);
}

async function submitExam() {
    clearInterval(timerInterval);
    
    // Gather answers
    const answers = {};
    const radios = document.querySelectorAll('input[type="radio"]:checked');
    radios.forEach(radio => {
        const qId = radio.name.split('_')[1];
        answers[qId] = radio.value;
    });
    
    try {
        const response = await fetch('/api/submit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ answers })
        });
        
        const data = await response.json();
        if (data.success) {
            document.getElementById('questions-container').style.display = 'none';
            document.getElementById('submit-btn').style.display = 'none';
            document.getElementById('result-msg').innerText = `Exam submitted successfully! Score: ${data.score}/${data.total}`;
            document.getElementById('proctor-video').style.display = 'none'; // Stop video feed
        }
    } catch (err) {
        console.error(err);
        alert('Error submitting exam.');
    }
}

async function logout() {
    await fetch('/api/logout', { method: 'POST' });
    window.location.href = '/';
}

// Initialize
window.onload = fetchQuestions;
