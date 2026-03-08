# AI-Driven Adaptive Diagnostic Engine

A professional-grade 1-Dimension Adaptive Testing Prototype built with FastAPI, MongoDB, and OpenAI. It determines student proficiency levels dynamically using Item Response Theory (IRT).

## Features
- **IRT-Based Adaptive Logic**: Dynamically adjusts question difficulty based on student performance.
- **Rasch Model Implementation**: Uses the 1PL IRT model to estimate student ability ($\theta$) after every response.
- **AI-Powered Insights**: Generates a personalized 3-step study plan using LLMs based on weakness analysis.
- **Premium UI**: Modern dark-mode interface with glassmorphism and real-time ability tracking charts.

## Tech Stack
- **Backend**: Python (FastAPI)
- **Database**: MongoDB (Motor for async)
- **AI**: OpenAI GPT-3.5 API
- **Frontend**: Vanilla HTML5, CSS3, JavaScript (Chart.js)

## Setup & Running

### Prerequisites
- Python 3.8+
- MongoDB (Running locally on `mongodb://localhost:27017`)
- OpenAI API Key (Optional, for Study Plan)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the root directory:
```env
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=adaptive_testing
OPENAI_API_KEY=your_key_here
```

### 3. Seed the Database
Seed 20 GRE-style questions into your MongoDB:
```bash
python -m scripts.seed_questions
```

### 4. Start the Backend
```bash
uvicorn app.main:app --reload
```

### 5. Open the Frontend
Simply open `frontend/index.html` in any modern browser.

## Adaptive Algorithm Logic
The system uses a **Simplified Rasch Model**. 
- **Probability of Correct Answer**: $P(\text{correct}) = \frac{1}{1 + e^{-(\theta - \beta)}}$
- **Update Rule**: $\theta_{new} = \theta_{old} + K \cdot (\text{result} - P(\text{correct}))$, where result is 1 (Correct) or 0 (Incorrect).
- **Selection**: The engine selects the next question by minimizing $|\beta - \theta_{current}|$ among unasked questions.

## API Documentation
- `POST /start-session`: Initializes a new user session.
- `GET /next-question/{session_id}`: Retrieves the next optimal question based on current ability.
- `POST /submit-answer`: Submits an answer, updates the ability score, and returns feedback.
- `GET /results/{session_id}`: Finalizes the session and returns the AI-generated study plan.

## AI Log
During development, AI (Antigravity/Cursor) was used to:
1. **Bootstrap Schema**: Rapidly design Pydantic models for MongoDB documents.
2. **IRT Math**: Verify the sigmoid function implementation for the Rasch model.
3. **Frontend Aesthetics**: Generate the glassmorphism CSS tokens and the background blob animations.
4. **Challenge**: Precise mathematical balancing of the $K$ factor in IRT updates required iterative manual refinement to ensure the ability score didn't fluctuate too violently in a 10-question span.

---
*Created by Antigravity AI for Professional Assignment.*
