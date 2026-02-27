from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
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
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class UserRole(str, Enum):
    ADMIN = "admin"
    RESPONDENT = "respondent"

class AuthProvider(str, Enum):
    LOCAL = "local"
    GOOGLE = "google"
    MICROSOFT = "microsoft"

class SurveyStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"

class QuestionType(str, Enum):
    MCQ = "mcq"
    RATING = "rating"
    OPEN = "open"
    BOOLEAN = "boolean"

# User Models
class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: UserRole = UserRole.RESPONDENT

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None

class UserInDB(UserBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    auth_provider: AuthProvider = AuthProvider.LOCAL
    provider_id: Optional[str] = None
    picture_url: Optional[str] = None
    email_verified: bool = False
    hashed_password: Optional[str] = None
    last_login_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class User(UserBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    auth_provider: AuthProvider = AuthProvider.LOCAL
    provider_id: Optional[str] = None
    picture_url: Optional[str] = None
    email_verified: bool = False
    last_login_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Question Models
class FollowUpLogic(BaseModel):
    trigger: str
    follow_up_question: str

class Question(BaseModel):
    question_id: int
    text: str
    type: QuestionType
    options: Optional[List[str]] = None
    follow_up_logic: Optional[FollowUpLogic] = None
    required: bool = True

# Survey Models
class SurveyBase(BaseModel):
    title: str
    goal: str
    questions: List[Question]

class SurveyCreate(SurveyBase):
    pass

class SurveyUpdate(BaseModel):
    title: Optional[str] = None
    goal: Optional[str] = None
    questions: Optional[List[Question]] = None
    status: Optional[SurveyStatus] = None

class SurveyInDB(SurveyBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    created_by: PyObjectId
    status: SurveyStatus = SurveyStatus.DRAFT
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class Survey(SurveyBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    created_by: PyObjectId
    status: SurveyStatus = SurveyStatus.DRAFT
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Response Models
class Answer(BaseModel):
    question_id: int
    answer: Any
    follow_up: Optional[str] = None

class ResponseCreate(BaseModel):
    survey_id: PyObjectId
    respondent_id: PyObjectId
    responses: List[Answer]

class ResponseInDB(ResponseCreate):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    submitted_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class Response(ResponseCreate):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    submitted_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# AI Insight Models
class Theme(BaseModel):
    name: str
    count: int
    examples: List[str]

class SentimentTheme(BaseModel):
    theme: str
    sentiment: str

class Sentiment(BaseModel):
    overall: str
    themes: Dict[str, str]

class PainPoint(BaseModel):
    theme: str
    problem: str
    examples: Optional[List[str]] = None

class Recommendation(BaseModel):
    priority: str
    action: str
    theme: str

class AIInsightCreate(BaseModel):
    survey_id: PyObjectId
    themes: List[Theme]
    sentiment: Sentiment
    pain_points: List[PainPoint]
    recommendations: List[Recommendation]

class AIInsightInDB(AIInsightCreate):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class AIInsight(AIInsightCreate):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Authentication Models
class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str
