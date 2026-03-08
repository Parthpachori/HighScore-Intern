import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "adaptive_testing")

questions = [
    {
        "text": "The laconic nature of his speech made it difficult to understand his true intentions.",
        "options": ["Verbose", "Brief", "Complex", "Cheerful"],
        "correct_answer": 1,
        "difficulty": 0.3,
        "topic": "Vocabulary",
        "tags": ["verbal", "adjectives"]
    },
    {
        "text": "If x + 5 = 12, what is the value of x^2?",
        "options": ["49", "144", "25", "36"],
        "correct_answer": 0,
        "difficulty": 0.2,
        "topic": "Algebra",
        "tags": ["math", "basics"]
    },
    {
        "text": "The ephemeral nature of the morning dew reminded her of the fleeting moments of youth.",
        "options": ["Eternal", "Lasting", "Short-lived", "Beautiful"],
        "correct_answer": 2,
        "difficulty": 0.5,
        "topic": "Vocabulary",
        "tags": ["verbal", "advanced"]
    },
    {
        "text": "Solve for x: 3x - 7 = 2x + 5.",
        "options": ["2", "12", "15", "5"],
        "correct_answer": 1,
        "difficulty": 0.4,
        "topic": "Algebra",
        "tags": ["math", "equations"]
    },
    {
        "text": "What is the area of a circle with a radius of 7? (Use pi = 22/7)",
        "options": ["154", "44", "49", "14"],
        "correct_answer": 0,
        "difficulty": 0.5,
        "topic": "Geometry",
        "tags": ["math", "area"]
    },
    {
        "text": "Choose the synonym for 'Abase'.",
        "options": ["Honor", "Degrade", "Increase", "Elevate"],
        "correct_answer": 1,
        "difficulty": 0.7,
        "topic": "Vocabulary",
        "tags": ["verbal", "hard"]
    },
    {
        "text": "In a right-angled triangle, if the legs are 3 and 4, what is the hypotenuse?",
        "options": ["5", "7", "12", "6"],
        "correct_answer": 0,
        "difficulty": 0.3,
        "topic": "Geometry",
        "tags": ["math", "pythagoras"]
    },
    {
        "text": "Which of these is a solution to x^2 - 5x + 6 = 0?",
        "options": ["1", "2", "4", "5"],
        "correct_answer": 1,
        "difficulty": 0.6,
        "topic": "Algebra",
        "tags": ["math", "quadratics"]
    },
    {
        "text": "The CEO's decision was 'arbitrary', meaning it was based on:",
        "options": ["Random choice", "Legal requirements", "Careful planning", "Scientific data"],
        "correct_answer": 0,
        "difficulty": 0.6,
        "topic": "Vocabulary",
        "tags": ["verbal", "professional"]
    },
    {
        "text": "What is the sum of the interior angles of a hexagon?",
        "options": ["360", "540", "720", "900"],
        "correct_answer": 2,
        "difficulty": 0.7,
        "topic": "Geometry",
        "tags": ["math", "polygons"]
    },
    {
        "text": "If 2^x = 32, find x.",
        "options": ["4", "5", "6", "16"],
        "correct_answer": 1,
        "difficulty": 0.4,
        "topic": "Algebra",
        "tags": ["math", "exponents"]
    },
    {
        "text": "Choose the most appropriate word: The judge was ____, showing no bias towards either party.",
        "options": ["Prejudiced", "Apathetic", "Disinterested", "Interested"],
        "correct_answer": 2,
        "difficulty": 0.8,
        "topic": "Vocabulary",
        "tags": ["verbal", "nuance"]
    },
    {
        "text": "A car travels 300 miles in 5 hours. What is its average speed in mph?",
        "options": ["50", "60", "70", "80"],
        "correct_answer": 1,
        "difficulty": 0.2,
        "topic": "Data Interpretation",
        "tags": ["math", "speed"]
    },
    {
        "text": "Find the value of (2x + 3y) if x=2 and y=4.",
        "options": ["10", "14", "16", "20"],
        "correct_answer": 2,
        "difficulty": 0.3,
        "topic": "Algebra",
        "tags": ["math", "substitution"]
    },
    {
        "text": "What is the probability of flipping a fair coin and getting heads twice in a row?",
        "options": ["1/2", "1/4", "1/8", "1"],
        "correct_answer": 1,
        "difficulty": 0.5,
        "topic": "Data Interpretation",
        "tags": ["math", "probability"]
    },
    {
        "text": "The 'obsequious' assistant was always eager to please his boss.",
        "options": ["Rude", "Fawning", "Independent", "Capable"],
        "correct_answer": 1,
        "difficulty": 0.9,
        "topic": "Vocabulary",
        "tags": ["verbal", "extremely hard"]
    },
    {
        "text": "If the volume of a cube is 27, what is the length of one side?",
        "options": ["3", "9", "6", "2"],
        "correct_answer": 0,
        "difficulty": 0.4,
        "topic": "Geometry",
        "tags": ["math", "volume"]
    },
    {
        "text": "Simplify: (x^2 * x^3) / x^4.",
        "options": ["x", "x^2", "x^5", "1"],
        "correct_answer": 0,
        "difficulty": 0.4,
        "topic": "Algebra",
        "tags": ["math", "indices"]
    },
    {
        "text": "A bag contains 3 red balls and 7 blue balls. What is the ratio of red to total balls?",
        "options": ["3:7", "7:3", "3:10", "10:3"],
        "correct_answer": 2,
        "difficulty": 0.3,
        "topic": "Data Interpretation",
        "tags": ["math", "ratios"]
    },
    {
        "text": "The 'mitigation' of the disaster was due to early warning systems.",
        "options": ["Aggravation", "Reduction", "Detection", "Creation"],
        "correct_answer": 1,
        "difficulty": 0.7,
        "topic": "Vocabulary",
        "tags": ["verbal", "context"]
    }
]

async def seed_data():
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[DATABASE_NAME]
    collection = db["questions"]
    
    # Clear existing questions
    await collection.delete_many({})
    
    # Insert new questions
    result = await collection.insert_many(questions)
    print(f"Successfully seeded {len(result.inserted_ids)} questions.")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_data())
