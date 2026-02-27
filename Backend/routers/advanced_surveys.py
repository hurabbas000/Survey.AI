from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from models.advanced import (
    AdvancedSurvey, SurveySection, AdvancedQuestion, 
    SurveyResponse, QuestionAnalytics, SurveyTemplate,
    SurveyBranch, ConditionalPath
)
from models import User
from database import get_surveys_collection, get_responses_collection
from auth import get_current_active_user
from bson import ObjectId
from datetime import datetime
import json

router = APIRouter()

@router.post("/advanced", response_model=dict)
async def create_advanced_survey(
    survey: AdvancedSurvey,
    current_user: User = Depends(get_current_active_user)
):
    """Create an advanced survey with conditional logic"""
    try:
        survey_doc = {
            **survey.dict(),
            "created_by": ObjectId(current_user.id),
            "status": "draft",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "version": "advanced"
        }
        
        surveys_collection = get_surveys_collection()
        result = await surveys_collection.insert_one(survey_doc)
        
        return {
            "survey_id": str(result.inserted_id),
            "message": "Advanced survey created successfully"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create advanced survey: {str(e)}"
        )

@router.get("/{survey_id}/questions")
async def get_survey_questions(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get survey questions with conditional logic applied"""
    try:
        survey_object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": survey_object_id})
    
    if not survey_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Survey not found"
        )
    
    # Check if user has access
    if (current_user.role != "admin" and 
        str(survey_doc["created_by"]) != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this survey"
        )
    
    # Process conditional logic and return appropriate questions
    processed_questions = await process_conditional_logic(survey_doc)
    
    return {
        "survey_id": survey_id,
        "title": survey_doc.get("title"),
        "description": survey_doc.get("description"),
        "settings": survey_doc.get("settings", {}),
        "questions": processed_questions
    }

@router.post("/{survey_id}/responses/advanced")
async def submit_advanced_response(
    survey_id: str,
    response: SurveyResponse,
    current_user: User = Depends(get_current_active_user)
):
    """Submit response with conditional logic handling"""
    try:
        survey_object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    # Validate survey exists and is active
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": survey_object_id})
    
    if not survey_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Survey not found"
        )
    
    if survey_doc.get("status") != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Survey is not active"
        )
    
    # Process response with conditional logic
    processed_response = await process_response_logic(response, survey_doc)
    
    # Save response
    responses_collection = get_responses_collection()
    response_doc = {
        **processed_response.dict(),
        "survey_id": survey_object_id,
        "respondent_id": ObjectId(current_user.id),
        "submitted_at": datetime.utcnow()
    }
    
    result = await responses_collection.insert_one(response_doc)
    
    return {
        "response_id": str(result.inserted_id),
        "message": "Response submitted successfully"
    }

@router.get("/{survey_id}/analytics")
async def get_survey_analytics(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive analytics for a survey"""
    try:
        survey_object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    # Check permissions
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": survey_object_id})
    
    if not survey_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Survey not found"
        )
    
    if (current_user.role != "admin" and 
        str(survey_doc["created_by"]) != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view analytics for this survey"
        )
    
    # Generate analytics
    analytics = await generate_survey_analytics(survey_object_id)
    
    return analytics

@router.post("/templates")
async def create_survey_template(
    template: SurveyTemplate,
    current_user: User = Depends(get_current_active_user)
):
    """Create a reusable survey template"""
    try:
        template_doc = {
            **template.dict(),
            "created_by": ObjectId(current_user.id),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        templates_collection = get_surveys_collection()  # Using same collection for now
        result = await templates_collection.insert_one(template_doc)
        
        return {
            "template_id": str(result.inserted_id),
            "message": "Template created successfully"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create template: {str(e)}"
        )

@router.get("/templates")
async def get_survey_templates(
    category: Optional[str] = None,
    current_user: User = Depends(get_current_active_user)
):
    """Get available survey templates"""
    templates_collection = get_surveys_collection()
    
    query = {"template_id": {"$exists": True}}
    if category:
        query["category"] = category
    
    templates_cursor = templates_collection.find(query)
    templates = []
    
    async for template_doc in templates_cursor:
        templates.append(template_doc)
    
    return {"templates": templates}

async def process_conditional_logic(survey_doc: dict) -> List[AdvancedQuestion]:
    """Process conditional logic to determine which questions to show"""
    all_questions = []
    
    sections = survey_doc.get("sections", [])
    for section in sections:
        questions = section.get("questions", [])
        
        for question in questions:
            # Check if question should be shown based on logic
            if should_show_question(question, {}):  # Pass empty context for initial load
                all_questions.append(question)
    
    return all_questions

async def process_response_logic(response: SurveyResponse, survey_doc: dict) -> SurveyResponse:
    """Process response based on conditional logic"""
    # This is a simplified version - in production, you'd need to track
    # the user's path through the survey and apply logic accordingly
    
    processed_responses = []
    
    for resp in response.responses:
        question_id = resp.get("question_id")
        answer = resp.get("answer")
        
        # Apply validation rules
        question = find_question_by_id(survey_doc, question_id)
        if question and question.get("validation"):
            validation_result = validate_answer(answer, question["validation"])
            if not validation_result["valid"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Question {question_id}: {validation_result['message']}"
                )
        
        processed_responses.append(resp)
    
    response.responses = processed_responses
    return response

def should_show_question(question: AdvancedQuestion, context: dict) -> bool:
    """Determine if a question should be shown based on conditional logic"""
    logic = question.get("logic")
    if not logic:
        return True
    
    # For now, always show questions with logic
    # In production, implement proper conditional evaluation
    return True

def validate_answer(answer: Any, validation: dict) -> dict:
    """Validate answer against validation rules"""
    if validation.get("required") and (answer is None or answer == ""):
        return {"valid": False, "message": validation.get("custom_message", "This field is required")}
    
    if isinstance(answer, str):
        min_len = validation.get("min_length")
        max_len = validation.get("max_length")
        
        if min_len and len(answer) < min_len:
            return {"valid": False, "message": f"Minimum length is {min_len} characters"}
        
        if max_len and len(answer) > max_len:
            return {"valid": False, "message": f"Maximum length is {max_len} characters"}
    
    return {"valid": True, "message": "Valid"}

def find_question_by_id(survey_doc: dict, question_id: int) -> Optional[AdvancedQuestion]:
    """Find a question by its ID in the survey structure"""
    sections = survey_doc.get("sections", [])
    for section in sections:
        questions = section.get("questions", [])
        for question in questions:
            if question.get("question_id") == question_id:
                return question
    return None

async def generate_survey_analytics(survey_id: ObjectId) -> dict:
    """Generate comprehensive analytics for a survey"""
    responses_collection = get_responses_collection()
    
    # Get all responses
    responses_cursor = responses_collection.find({"survey_id": survey_id})
    responses = []
    async for response_doc in responses_cursor:
        responses.append(response_doc)
    
    total_responses = len(responses)
    completed_responses = len([r for r in responses if r.get("is_completed", True)])
    completion_rate = (completed_responses / total_responses * 100) if total_responses > 0 else 0
    
    # Calculate average time spent
    times = [r.get("time_spent_seconds", 0) for r in responses if r.get("time_spent_seconds")]
    avg_time = sum(times) / len(times) if times else 0
    
    # Generate question-level analytics
    question_analytics = []
    # This would need more complex logic to analyze each question type
    
    return {
        "total_responses": total_responses,
        "completion_rate": completion_rate,
        "average_time_seconds": avg_time,
        "question_analytics": question_analytics,
        "response_timeline": []  # Would implement timeline analysis
    }
