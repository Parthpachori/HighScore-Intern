import os
from fastapi import FastAPI, HTTPException, Body
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from .models import UserSession, Question, AnswerSubmission, Response, PyObjectId
from .engine import update_ability
from bson import ObjectId
from typing import List
import openai
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="Adaptive Diagnostic Engine")

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "adaptive_testing")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = AsyncIOMotorClient(MONGODB_URI)
db = client[DATABASE_NAME]

@app.on_event("startup")
async def startup_db_client():
    try:
        # Check connection on startup
        await client.admin.command('ping')
        print("Successfully connected to MongoDB.")
    except Exception as e:
        print(f"FAILED to connect to MongoDB: {e}")
    app.mongodb_client = client
    app.mongodb = db


@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongodb_client.close()

@app.post("/start-session", response_model=UserSession)
async def start_session(student_name: str = Body(..., embed=True)):
    session = UserSession(student_name=student_name)
    new_session = await db["user_sessions"].insert_one(session.dict(by_alias=True, exclude={"id"}))
    created_session = await db["user_sessions"].find_one({"_id": new_session.inserted_id})
    return created_session

@app.get("/next-question/{session_id}", response_model=Question)
async def get_next_question(session_id: str):
    session = await db["user_sessions"].find_one({"_id": ObjectId(session_id)})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session["status"] == "completed":
        raise HTTPException(status_code=400, detail="Session already completed")

    current_ability = session["current_ability"]
    asked_questions = session["questions_asked"]
    
    # Find the question closest to current ability that hasn't been asked
    pipeline = [
        {"$match": {"_id": {"$nin": [ObjectId(q_id) for q_id in asked_questions]}}},
        {"$addFields": {"diff": {"$abs": {"$subtract": ["$difficulty", current_ability]}}}},
        {"$sort": {"diff": 1}},
        {"$limit": 1}
    ]
    
    cursor = db["questions"].aggregate(pipeline)
    result = await cursor.to_list(length=1)
    
    if not result:
        raise HTTPException(status_code=404, detail="No more questions available")
    
    return result[0]

@app.post("/submit-answer")
async def submit_answer(submission: AnswerSubmission):
    session = await db["user_sessions"].find_one({"_id": ObjectId(submission.session_id)})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    question = await db["questions"].find_one({"_id": ObjectId(submission.question_id)})
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    is_correct = submission.selected_option == question["correct_answer"]
    
    # Update ability score
    new_ability = update_ability(
        session["current_ability"],
        question["difficulty"],
        is_correct
    )
    
    # Track response
    response = Response(
        question_id=submission.question_id,
        is_correct=is_correct,
        difficulty=question["difficulty"]
    )
    
    questions_asked = session["questions_asked"]
    questions_asked.append(submission.question_id)
    
    status = "active"
    if len(questions_asked) >= 10:
        status = "completed"
    
    await db["user_sessions"].update_one(
        {"_id": ObjectId(submission.session_id)},
        {
            "$set": {
                "current_ability": new_ability,
                "questions_asked": questions_asked,
                "status": status
            },
            "$push": {"responses": response.dict()}
        }
    )
    
    return {
        "is_correct": is_correct,
        "new_ability": new_ability,
        "status": status,
        "correct_answer": question["correct_answer"]
    }

@app.get("/results/{session_id}")
async def get_results(session_id: str):
    session = await db["user_sessions"].find_one({"_id": ObjectId(session_id)})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session["status"] != "completed":
        return {"session": session, "message": "Test in progress"}
    
    if session.get("study_plan"):
        return session

    # Generate Study Plan with AI
    responses = session["responses"]
    weak_topics = {}
    
    for resp in responses:
        q = await db["questions"].find_one({"_id": ObjectId(resp["question_id"])})
        topic = q["topic"]
        if not resp["is_correct"]:
            weak_topics[topic] = weak_topics.get(topic, 0) + 1

    prompt = f"""
    Based on the following student performance data from a GRE-style adaptive test:
    - Final Ability Score (0.1 - 1.0): {session['current_ability']}
    - Topics with mistakes: {weak_topics}
    - Total questions answered: {len(responses)}
    
    Generate a 3-step personalized study plan. Focus on specific strategies for their weaknesses.
    Keep it concise and professional.
    """
    
    try:
        if not OPENAI_API_KEY:
            study_plan = "Study plan generation disabled (No API Key). Focus on: " + ", ".join(weak_topics.keys())
        else:
            client_ai = openai.OpenAI(api_key=OPENAI_API_KEY)
            response = client_ai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}]
            )
            study_plan = response.choices[0].message.content
    except Exception as e:
        study_plan = f"AI Error: {str(e)}"
    
    await db["user_sessions"].update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {"study_plan": study_plan}}
    )
    
    session["study_plan"] = study_plan
    return session
