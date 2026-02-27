from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from models import AIInsight, AIInsightCreate, User, Survey, Response, Theme, Sentiment, PainPoint, Recommendation
from database import get_ai_insights_collection, get_surveys_collection, get_responses_collection
from auth import get_current_active_user
from bson import ObjectId
from services.ai_service import ai_service

router = APIRouter()

@router.post("/surveys/{survey_id}/analyze", response_model=AIInsight)
async def analyze_survey_responses(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Run comprehensive AI analysis on survey responses"""
    try:
        survey_object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    # Check if survey exists and user has access
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": survey_object_id})
    
    if not survey_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Survey not found"
        )
    
    # Check if user has access to this survey
    if (current_user.role != "admin" and 
        str(survey_doc["created_by"]) != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to analyze this survey"
        )
    
    # Get all responses for this survey
    responses_collection = get_responses_collection()
    responses_cursor = responses_collection.find({"survey_id": survey_object_id})
    
    responses = []
    async for response_doc in responses_cursor:
        responses.append(Response(**response_doc))
    
    if not responses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No responses found for this survey"
        )
    
    # Generate comprehensive AI insights
    try:
        insights_data = await ai_service.generate_comprehensive_insights(survey_doc, responses)
        
        # Create AIInsightCreate object
        insights_create = AIInsightCreate(
            survey_id=survey_object_id,
            themes=[
                Theme(
                    name=theme.get('name', ''),
                    count=theme.get('count', 0),
                    examples=theme.get('examples', [])
                ) for theme in insights_data.get('themes', [])
            ],
            sentiment=Sentiment(
                overall=insights_data.get('sentiment', {}).get('overall', 'Neutral'),
                themes=insights_data.get('sentiment', {}).get('themes', {})
            ),
            pain_points=[
                PainPoint(
                    theme=pp.get('theme', ''),
                    problem=pp.get('problem', ''),
                    examples=pp.get('examples', [])
                ) for pp in insights_data.get('pain_points', [])
            ],
            recommendations=[
                Recommendation(
                    priority=rec.get('priority', 'Medium'),
                    action=rec.get('title', rec.get('action', '')),
                    theme=rec.get('theme', '')
                ) for rec in insights_data.get('recommendations', [])
            ]
        )
        
        # Save insights to database
        insights_collection = get_ai_insights_collection()
        result = await insights_collection.insert_one(insights_create.dict(by_alias=True))
        
        # Return the created insights
        created_insights = await insights_collection.find_one({"_id": result.inserted_id})
        return AIInsight(**created_insights)
        
    except Exception as e:
        print(f"Error generating AI insights: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate AI insights: {str(e)}"
        )

@router.get("/surveys/{survey_id}/insights", response_model=AIInsight)
async def get_survey_insights(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get the last AI analysis for a survey"""
    try:
        survey_object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    # Check if survey exists and user has access
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": survey_object_id})
    
    if not survey_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Survey not found"
        )
    
    # Check if user has access to this survey
    if (current_user.role != "admin" and 
        str(survey_doc["created_by"]) != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this survey's insights"
        )
    
    # Get the latest insights for this survey
    insights_collection = get_ai_insights_collection()
    insights_doc = await insights_collection.find_one(
        {"survey_id": survey_object_id},
        sort=[("generated_at", -1)]
    )
    
    if not insights_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No insights found for this survey"
        )
    
    return AIInsight(**insights_doc)

@router.post("/generate-questions")
async def generate_survey_questions(goal: str, num_questions: int = 5):
    """Generate survey questions using enhanced AI service"""
    try:
        questions = await ai_service.generate_survey_questions(goal, num_questions)
        return {"questions": questions}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate questions: {str(e)}"
        )

