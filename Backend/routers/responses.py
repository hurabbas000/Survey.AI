from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from models import Response, ResponseCreate, User, Survey
from database import get_responses_collection, get_surveys_collection
from auth import get_current_active_user
from bson import ObjectId

router = APIRouter()

@router.post("/surveys/{survey_id}/responses", response_model=Response)
async def submit_response(
    survey_id: str,
    response: ResponseCreate,
    current_user: User = Depends(get_current_active_user)
):
    """Submit a survey response"""
    try:
        survey_object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    # Check if survey exists and is active
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": survey_object_id})
    
    if not survey_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Survey not found"
        )
    
    if survey_doc["status"] != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Survey is not active"
        )
    
    # Create response
    response_in_db = ResponseCreate(
        survey_id=survey_object_id,
        respondent_id=ObjectId(current_user.id),
        responses=response.responses
    )
    
    responses_collection = get_responses_collection()
    result = await responses_collection.insert_one(response_in_db.dict(by_alias=True))
    
    # Return the created response
    created_response = await responses_collection.find_one({"_id": result.inserted_id})
    return Response(**created_response)

@router.get("/surveys/{survey_id}/responses", response_model=List[Response])
async def list_survey_responses(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """List all responses for a survey"""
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
    
    # Check if user has access to this survey's responses
    if (current_user.role != "admin" and 
        str(survey_doc["created_by"]) != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this survey's responses"
        )
    
    responses_collection = get_responses_collection()
    responses_cursor = responses_collection.find({"survey_id": survey_object_id})
    
    responses = []
    async for response_doc in responses_cursor:
        responses.append(Response(**response_doc))
    
    return responses
