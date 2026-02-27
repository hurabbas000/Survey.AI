from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from models import Survey, SurveyCreate, SurveyUpdate, SurveyInDB, User, SurveyStatus
from database import get_surveys_collection
from auth import get_current_active_user
from bson import ObjectId

router = APIRouter()

@router.post("/", response_model=Survey)
async def create_survey(
    survey: SurveyCreate, 
    current_user: User = Depends(get_current_active_user)
):
    """Create a new survey"""
    survey_in_db = SurveyInDB(
        **survey.dict(),
        created_by=ObjectId(current_user.id)
    )
    
    surveys_collection = get_surveys_collection()
    result = await surveys_collection.insert_one(survey_in_db.dict(by_alias=True))
    
    # Return the created survey with ID
    created_survey = await surveys_collection.find_one({"_id": result.inserted_id})
    return Survey(**created_survey)

@router.get("/", response_model=List[Survey])
async def list_surveys(
    current_user: User = Depends(get_current_active_user)
):
    """List all surveys for the current user"""
    surveys_collection = get_surveys_collection()
    
    # If admin, return all surveys; otherwise, return user's surveys
    if current_user.role == "admin":
        surveys_cursor = surveys_collection.find()
    else:
        surveys_cursor = surveys_collection.find({"created_by": ObjectId(current_user.id)})
    
    surveys = []
    async for survey_doc in surveys_cursor:
        surveys.append(Survey(**survey_doc))
    
    return surveys

@router.get("/{survey_id}", response_model=Survey)
async def get_survey(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific survey"""
    try:
        object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": object_id})
    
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
            detail="Not authorized to access this survey"
        )
    
    return Survey(**survey_doc)

@router.patch("/{survey_id}", response_model=Survey)
async def update_survey(
    survey_id: str,
    survey_update: SurveyUpdate,
    current_user: User = Depends(get_current_active_user)
):
    """Update a survey"""
    try:
        object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": object_id})
    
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
            detail="Not authorized to update this survey"
        )
    
    # Update survey
    update_data = survey_update.dict(exclude_unset=True)
    if update_data:
        await surveys_collection.update_one(
            {"_id": object_id},
            {"$set": update_data}
        )
    
    # Return updated survey
    updated_survey = await surveys_collection.find_one({"_id": object_id})
    return Survey(**updated_survey)

@router.post("/{survey_id}/activate")
async def activate_survey(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Activate a survey"""
    try:
        object_id = ObjectId(survey_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid survey ID"
        )
    
    surveys_collection = get_surveys_collection()
    survey_doc = await surveys_collection.find_one({"_id": object_id})
    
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
            detail="Not authorized to activate this survey"
        )
    
    # Activate survey
    await surveys_collection.update_one(
        {"_id": object_id},
        {"$set": {"status": SurveyStatus.ACTIVE}}
    )
    
    return {"message": "Survey activated successfully"}
