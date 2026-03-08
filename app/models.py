from pydantic import BaseModel, Field
from typing import List, Optional
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")

class Question(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    text: str
    options: List[str]
    correct_answer: int
    difficulty: float
    topic: str
    tags: List[str]

    class Config:
        json_encoders = {ObjectId: str}
        populate_by_name = True

class Response(BaseModel):
    question_id: str
    is_correct: bool
    difficulty: float

class UserSession(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    student_name: str
    current_ability: float = 0.5
    responses: List[Response] = []
    questions_asked: List[str] = []
    status: str = "active"
    study_plan: Optional[str] = None

    class Config:
        json_encoders = {ObjectId: str}
        populate_by_name = True

class AnswerSubmission(BaseModel):
    session_id: str
    question_id: str
    selected_option: int
