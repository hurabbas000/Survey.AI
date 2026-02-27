from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import StreamingResponse
from typing import Optional, List
from models import User
from database import get_surveys_collection, get_responses_collection, get_ai_insights_collection
from auth import get_current_active_user
from services.report_service import report_service
from bson import ObjectId
import io

router = APIRouter()

@router.post("/{survey_id}/generate")
async def generate_report(
    survey_id: str,
    report_type: str = "pdf",
    current_user: User = Depends(get_current_active_user)
):
    """Generate and download survey report"""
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
            detail="Not authorized to generate reports for this survey"
        )
    
    # Get responses data
    responses_collection = get_responses_collection()
    responses_cursor = responses_collection.find({"survey_id": survey_object_id})
    responses_data = []
    async for response_doc in responses_cursor:
        responses_data.append(response_doc)
    
    # Get AI insights if available
    insights_collection = get_ai_insights_collection()
    insights_doc = await insights_collection.find_one(
        {"survey_id": survey_object_id},
        sort=[("generated_at", -1)]
    )
    
    # Generate report based on type
    if report_type.lower() == "pdf":
        report_data = await report_service.generate_pdf_report(
            survey_doc, responses_data, insights_doc
        )
        
        return StreamingResponse(
            io.BytesIO(report_data),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=survey_{survey_id}_report.pdf"}
        )
    
    elif report_type.lower() == "csv":
        report_data = await report_service.generate_csv_report(survey_doc, responses_data)
        
        return StreamingResponse(
            io.BytesIO(report_data),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=survey_{survey_id}_responses.csv"}
        )
    
    elif report_type.lower() == "pptx":
        report_data = await report_service.generate_powerpoint_report(
            survey_doc, responses_data, insights_doc
        )
        
        return StreamingResponse(
            io.BytesIO(report_data),
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            headers={"Content-Disposition": f"attachment; filename=survey_{survey_id}_presentation.pptx"}
        )
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid report type. Supported types: pdf, csv, pptx"
        )

@router.get("/{survey_id}/available")
async def get_available_reports(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get list of available report types for a survey"""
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
            detail="Not authorized to access reports for this survey"
        )
    
    # Check if survey has responses
    responses_collection = get_responses_collection()
    response_count = await responses_collection.count_documents({"survey_id": survey_object_id})
    
    # Check if AI insights are available
    insights_collection = get_ai_insights_collection()
    insights_count = await insights_collection.count_documents({"survey_id": survey_object_id})
    
    available_reports = [
        {
            "type": "pdf",
            "name": "Comprehensive PDF Report",
            "description": "Full survey analysis with charts and insights",
            "available": response_count > 0,
            "includes_ai_insights": insights_count > 0
        },
        {
            "type": "csv",
            "name": "Raw Data Export (CSV)",
            "description": "All response data in CSV format",
            "available": response_count > 0,
            "includes_ai_insights": False
        },
        {
            "type": "pptx",
            "name": "PowerPoint Presentation",
            "description": "Executive summary presentation with key findings",
            "available": response_count > 0,
            "includes_ai_insights": insights_count > 0
        }
    ]
    
    return {
        "survey_id": survey_id,
        "survey_title": survey_doc.get("title"),
        "response_count": response_count,
        "has_insights": insights_count > 0,
        "available_reports": available_reports
    }

@router.get("/{survey_id}/preview")
async def preview_report(
    survey_id: str,
    report_type: str = "pdf",
    current_user: User = Depends(get_current_active_user)
):
    """Get a preview of report metadata without generating the full report"""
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
            detail="Not authorized to access reports for this survey"
        )
    
    # Get basic statistics for preview
    responses_collection = get_responses_collection()
    responses_cursor = responses_collection.find({"survey_id": survey_object_id})
    responses_data = []
    async for response_doc in responses_cursor:
        responses_data.append(response_doc)
    
    # Calculate basic stats
    total_responses = len(responses_data)
    completed_responses = len([r for r in responses_data if r.get("is_completed", True)])
    completion_rate = (completed_responses / total_responses * 100) if total_responses > 0 else 0
    
    # Get question count
    question_count = 0
    sections = survey_doc.get("sections", [])
    for section in sections:
        question_count += len(section.get("questions", []))
    
    preview_data = {
        "survey_id": survey_id,
        "survey_title": survey_doc.get("title"),
        "report_type": report_type,
        "statistics": {
            "total_responses": total_responses,
            "completed_responses": completed_responses,
            "completion_rate": round(completion_rate, 1),
            "total_questions": question_count
        },
        "estimated_size": {
            "pdf": "~2-5 MB" if total_responses > 100 else "~500 KB - 2 MB",
            "csv": "~100 KB - 1 MB",
            "pptx": "~1-3 MB" if total_responses > 50 else "~500 KB - 1 MB"
        },
        "generation_time": {
            "pdf": "~30-60 seconds",
            "csv": "~5-10 seconds",
            "pptx": "~20-45 seconds"
        }
    }
    
    return preview_data

@router.post("/batch")
async def generate_batch_reports(
    survey_ids: List[str],
    report_type: str = "pdf",
    current_user: User = Depends(get_current_active_user)
):
    """Generate reports for multiple surveys at once"""
    if len(survey_ids) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot generate more than 10 reports at once"
        )
    
    results = []
    errors = []
    
    for survey_id in survey_ids:
        try:
            # Check permissions for each survey
            surveys_collection = get_surveys_collection()
            survey_doc = await surveys_collection.find_one({"_id": ObjectId(survey_id)})
            
            if not survey_doc:
                errors.append(f"Survey {survey_id}: Not found")
                continue
            
            if (current_user.role != "admin" and 
                str(survey_doc["created_by"]) != current_user.id):
                errors.append(f"Survey {survey_id}: Access denied")
                continue
            
            # Get responses
            responses_collection = get_responses_collection()
            responses_cursor = responses_collection.find({"survey_id": ObjectId(survey_id)})
            responses_data = []
            async for response_doc in responses_cursor:
                responses_data.append(response_doc)
            
            if not responses_data:
                errors.append(f"Survey {survey_id}: No responses available")
                continue
            
            # Get insights
            insights_collection = get_ai_insights_collection()
            insights_doc = await insights_collection.find_one(
                {"survey_id": ObjectId(survey_id)},
                sort=[("generated_at", -1)]
            )
            
            # Generate report
            if report_type.lower() == "pdf":
                report_data = await report_service.generate_pdf_report(
                    survey_doc, responses_data, insights_doc
                )
                filename = f"survey_{survey_id}_report.pdf"
                media_type = "application/pdf"
            
            elif report_type.lower() == "csv":
                report_data = await report_service.generate_csv_report(survey_doc, responses_data)
                filename = f"survey_{survey_id}_responses.csv"
                media_type = "text/csv"
            
            elif report_type.lower() == "pptx":
                report_data = await report_service.generate_powerpoint_report(
                    survey_doc, responses_data, insights_doc
                )
                filename = f"survey_{survey_id}_presentation.pptx"
                media_type = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
            
            else:
                errors.append(f"Survey {survey_id}: Invalid report type")
                continue
            
            results.append({
                "survey_id": survey_id,
                "survey_title": survey_doc.get("title"),
                "filename": filename,
                "media_type": media_type,
                "size_bytes": len(report_data),
                "status": "success"
            })
            
        except Exception as e:
            errors.append(f"Survey {survey_id}: {str(e)}")
    
    return {
        "batch_id": f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "report_type": report_type,
        "total_requested": len(survey_ids),
        "successful": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors
    }
