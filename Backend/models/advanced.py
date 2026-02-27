from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum
from bson import ObjectId

class JumpLogic(BaseModel):
    """Conditional jump logic for questions"""
    question_id: int
    operator: str  # "equals", "not_equals", "contains", "greater_than", "less_than"
    value: Any
    jump_to_question_id: Optional[int] = None

class QuestionLogic(BaseModel):
    """Advanced logic for questions"""
    jumps: List[JumpLogic] = []
    randomize_options: bool = False
    max_characters: Optional[int] = None
    min_characters: Optional[int] = None
    regex_pattern: Optional[str] = None
    regex_error_message: Optional[str] = None

class AdvancedQuestionType(str, Enum):
    TEXT = "text"
    PARAGRAPH = "paragraph"
    MULTIPLE_CHOICE = "multiple_choice"
    CHECKBOXES = "checkboxes"
    DROPDOWN = "dropdown"
    RATING = "rating"
    RATING_STAR = "rating_star"
    RATING_EMOJI = "rating_emoji"
    RATING_NPS = "rating_nps"
    BOOLEAN = "boolean"
    DATE = "date"
    TIME = "time"
    DATETIME = "datetime"
    NUMBER = "number"
    EMAIL = "email"
    PHONE = "phone"
    URL = "url"
    FILE_UPLOAD = "file_upload"
    MATRIX = "matrix"
    RANKING = "ranking"

class ValidationRule(BaseModel):
    """Validation rules for questions"""
    required: bool = True
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    min_value: Optional[Union[int, float]] = None
    max_value: Optional[Union[int, float]] = None
    pattern: Optional[str] = None
    custom_message: Optional[str] = None

class AdvancedQuestion(BaseModel):
    """Enhanced question model with advanced features"""
    question_id: int
    text: str
    description: Optional[str] = None
    type: AdvancedQuestionType
    options: Optional[List[Dict[str, Any]]] = None  # Can include value, label, image, etc.
    logic: Optional[QuestionLogic] = None
    validation: Optional[ValidationRule] = None
    category: Optional[str] = None
    page_break: bool = False
    hidden: bool = False

class SurveySection(BaseModel):
    """Survey section for grouping questions"""
    section_id: int
    title: Optional[str] = None
    description: Optional[str] = None
    questions: List[AdvancedQuestion]
    logic: Optional[Dict[str, Any]] = None  # Section-level logic

class AdvancedSurvey(BaseModel):
    """Enhanced survey model with advanced features"""
    title: str
    description: Optional[str] = None
    goal: str
    sections: List[SurveySection]
    settings: Optional[Dict[str, Any]] = None  # Survey-wide settings
    theme: Optional[str] = None  # Visual theme
    progress_bar: bool = True
    allow_backward: bool = True
    show_question_numbers: bool = True
    randomize_sections: bool = False
    randomize_questions: bool = False

class ConditionalPath(BaseModel):
    """Represents a conditional path through the survey"""
    path_id: str
    conditions: List[Dict[str, Any]]
    target_questions: List[int]
    description: Optional[str] = None

class SurveyResponse(BaseModel):
    """Enhanced response model"""
    response_id: Optional[str] = None
    survey_id: str
    respondent_id: str
    responses: List[Dict[str, Any]]
    current_question: Optional[int] = None
    is_completed: bool = False
    started_at: datetime
    completed_at: Optional[datetime] = None
    time_spent_seconds: Optional[int] = None
    device_info: Optional[Dict[str, Any]] = None
    location_info: Optional[Dict[str, Any]] = None

class ResponseAnalytics(BaseModel):
    """Analytics for survey responses"""
    total_responses: int
    completion_rate: float
    average_time_seconds: float
    drop_off_points: List[Dict[str, Any]]
    device_breakdown: Dict[str, int]
    location_breakdown: Dict[str, int]
    response_timeline: List[Dict[str, Any]]

class QuestionAnalytics(BaseModel):
    """Analytics for individual questions"""
    question_id: int
    question_text: str
    question_type: str
    total_responses: int
    skip_rate: float
    response_distribution: Dict[str, int]  # For MCQ, checkboxes, etc.
    average_rating: Optional[float] = None
    text_responses: List[str]  # For open-ended questions
    word_cloud_data: List[Dict[str, Any]]  # For text analysis
    response_time_stats: Dict[str, float]  # Min, max, avg response time

class SurveyTemplate(BaseModel):
    """Reusable survey template"""
    template_id: str
    name: str
    description: str
    category: str
    tags: List[str]
    survey_structure: AdvancedSurvey
    usage_count: int = 0
    rating: Optional[float] = None
    created_by: str
    created_at: datetime
    updated_at: datetime

class SurveyBranch(BaseModel):
    """Branching logic for surveys"""
    branch_id: str
    name: str
    conditions: List[Dict[str, Any]]
    target_section_id: Optional[int] = None
    target_question_id: Optional[int] = None
    else_target: Optional[Union[int, str]] = None  # What to do if conditions aren't met

class PipingVariable(BaseModel):
    """Variable for text piping in surveys"""
    variable_name: str
    source_question_id: int
    source_field: str  # "answer", "option_label", etc.
    default_value: Optional[str] = None
    format: Optional[str] = None  # Date format, number format, etc.
