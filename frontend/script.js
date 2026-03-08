const API_BASE = "http://localhost:8000";
let sessionId = null;
let currentQuestion = null;
let abilityHistory = [0.5];
let chart = null;
let questionCount = 0;

// UI Elements
const startScreen = document.getElementById('start-screen');
const quizScreen = document.getElementById('quiz-screen');
const resultsScreen = document.getElementById('results-screen');
const optionsContainer = document.getElementById('options-container');

// Start Assessment
document.getElementById('start-btn').addEventListener('click', async () => {
    const name = document.getElementById('username').value || "Student";
    try {
        const response = await fetch(`${API_BASE}/start-session`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ student_name: name })
        });
        const data = await response.json();
        sessionId = data._id;

        startScreen.classList.add('hidden');
        quizScreen.classList.remove('hidden');
        loadNextQuestion();
    } catch (error) {
        console.error("Error starting session:", error);
        alert("Make sure the backend is running at :8000");
    }
});

async function loadNextQuestion() {
    try {
        const response = await fetch(`${API_BASE}/next-question/${sessionId}`);
        if (response.status === 404) {
            showResults();
            return;
        }
        currentQuestion = await response.json();

        questionCount++;
        renderQuestion();
    } catch (error) {
        console.error("Error loading question:", error);
    }
}

function renderQuestion() {
    document.getElementById('question-topic').textContent = currentQuestion.topic;
    document.getElementById('question-text').textContent = currentQuestion.text;
    document.getElementById('question-number').textContent = `Question ${questionCount}/10`;
    document.getElementById('progress-bar').style.width = `${(questionCount - 1) * 10}%`;

    optionsContainer.innerHTML = '';
    currentQuestion.options.forEach((opt, idx) => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = opt;
        btn.onclick = () => submitAnswer(idx, btn);
        optionsContainer.appendChild(btn);
    });

    document.getElementById('feedback').classList.add('hidden');
}

async function submitAnswer(index, btn) {
    // Disable all buttons
    const buttons = optionsContainer.querySelectorAll('.option-btn');
    buttons.forEach(b => b.disabled = true);

    try {
        const response = await fetch(`${API_BASE}/submit-answer`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                question_id: currentQuestion._id,
                selected_option: index
            })
        });

        const result = await response.json();

        // Visual feedback
        if (result.is_correct) {
            btn.classList.add('correct');
        } else {
            btn.classList.add('wrong');
            buttons[result.correct_answer].classList.add('correct');
        }

        // Update stats
        abilityHistory.push(result.new_ability);
        document.getElementById('current-ability').textContent = `Ability: ${result.new_ability.toFixed(2)}`;

        document.getElementById('feedback').classList.remove('hidden');

        if (result.status === "completed") {
            document.getElementById('next-btn').textContent = "View Results";
            document.getElementById('next-btn').onclick = showResults;
        } else {
            document.getElementById('next-btn').textContent = "Next Question";
            document.getElementById('next-btn').onclick = loadNextQuestion;
        }
    } catch (error) {
        console.error("Error submitting answer:", error);
    }
}

async function showResults() {
    quizScreen.classList.add('hidden');
    resultsScreen.classList.remove('hidden');

    try {
        const response = await fetch(`${API_BASE}/results/${sessionId}`);
        const data = await response.json();

        document.getElementById('final-ability').textContent = data.current_ability.toFixed(2);

        // Handle LLM generated plan
        const studyPlanEl = document.getElementById('study-plan');
        studyPlanEl.innerHTML = data.study_plan || "Generating plan...";

        initChart();
    } catch (error) {
        console.error("Error fetching results:", error);
    }
}

function initChart() {
    const ctx = document.getElementById('abilityChart').getContext('2d');
    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: abilityHistory.map((_, i) => i === 0 ? "Baseline" : `Q${i}`),
            datasets: [{
                label: 'Ability Proficiency',
                data: abilityHistory,
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                borderWidth: 3,
                tension: 0.4,
                fill: true,
                pointBackgroundColor: '#6366f1',
                pointRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: false,
                    min: 0,
                    max: 1.2,
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#94a3b8' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}
