from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional, Dict, Any
from models import User
from database import get_surveys_collection, get_responses_collection, get_ai_insights_collection
from auth import get_current_active_user
from bson import ObjectId
from datetime import datetime, timedelta
import json
from collections import defaultdict, Counter

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_analytics(
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive dashboard analytics"""
    
    # Get user's surveys
    surveys_collection = get_surveys_collection()
    
    if current_user.role == "admin":
        surveys_cursor = surveys_collection.find({})
    else:
        surveys_cursor = surveys_collection.find({"created_by": ObjectId(current_user.id)})
    
    surveys = []
    async for survey_doc in surveys_cursor:
        surveys.append(survey_doc)
    
    # Calculate overview metrics
    total_surveys = len(surveys)
    active_surveys = len([s for s in surveys if s.get("status") == "active"])
    completed_surveys = len([s for s in surveys if s.get("status") == "completed"])
    
    # Get response analytics
    total_responses = 0
    total_completion_rate = 0
    survey_analytics = []
    
    for survey in surveys:
        survey_id = survey["_id"]
        responses_collection = get_responses_collection()
        
        # Get response count
        response_count = await responses_collection.count_documents({"survey_id": survey_id})
        total_responses += response_count
        
        # Get completion rate
        completed_count = await responses_collection.count_documents({
            "survey_id": survey_id,
            "is_completed": True
        })
        
        completion_rate = (completed_count / response_count * 100) if response_count > 0 else 0
        total_completion_rate += completion_rate
        
        # Get AI insights if available
        insights_collection = get_ai_insights_collection()
        insights_doc = await insights_collection.find_one(
            {"survey_id": survey_id},
            sort=[("generated_at", -1)]
        )
        
        survey_analytics.append({
            "survey_id": str(survey_id),
            "title": survey.get("title", "N/A"),
            "status": survey.get("status", "draft"),
            "created_at": survey.get("created_at"),
            "response_count": response_count,
            "completion_rate": round(completion_rate, 1),
            "has_insights": insights_doc is not None,
            "insights": insights_doc
        })
    
    # Calculate averages
    avg_completion_rate = total_completion_rate / total_surveys if total_surveys > 0 else 0
    
    # Get recent activity
    recent_activity = await get_recent_activity(current_user)
    
    # Get top performing surveys
    top_surveys = sorted(survey_analytics, key=lambda x: x["response_count"], reverse=True)[:5]
    
    return {
        "overview": {
            "total_surveys": total_surveys,
            "active_surveys": active_surveys,
            "completed_surveys": completed_surveys,
            "total_responses": total_responses,
            "average_completion_rate": round(avg_completion_rate, 1)
        },
        "survey_analytics": survey_analytics,
        "top_surveys": top_surveys,
        "recent_activity": recent_activity,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/surveys/{survey_id}/detailed")
async def get_survey_detailed_analytics(
    survey_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get detailed analytics for a specific survey"""
    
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
    
    # Get detailed response analytics
    responses_collection = get_responses_collection()
    responses_cursor = responses_collection.find({"survey_id": survey_object_id})
    responses = []
    async for response_doc in responses_cursor:
        responses.append(response_doc)
    
    # Generate comprehensive analytics
    analytics = await generate_comprehensive_analytics(survey_doc, responses)
    
    return analytics

@router.get("/surveys/{survey_id}/questions/{question_id}/analytics")
async def get_question_analytics(
    survey_id: str,
    question_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """Get analytics for a specific question"""
    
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
    
    # Get responses for this question
    responses_collection = get_responses_collection()
    responses_cursor = responses_collection.find({"survey_id": survey_object_id})
    responses = []
    async for response_doc in responses_cursor:
        responses.append(response_doc)
    
    # Analyze specific question
    question_analytics = await analyze_question_responses(survey_doc, question_id, responses)
    
    return question_analytics

@router.get("/trends")
async def get_analytics_trends(
    current_user: User = Depends(get_current_active_user),
    period: str = "30d"
):
    """Get analytics trends over time"""
    
    # Parse period
    days_map = {"7d": 7, "30d": 30, "90d": 90, "1y": 365}
    days = days_map.get(period, 30)
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get surveys created in period
    surveys_collection = get_surveys_collection()
    
    if current_user.role == "admin":
        surveys_cursor = surveys_collection.find({
            "created_at": {"$gte": start_date}
        })
    else:
        surveys_cursor = surveys_collection.find({
            "created_by": ObjectId(current_user.id),
            "created_at": {"$gte": start_date}
        })
    
    surveys_in_period = []
    async for survey_doc in surveys_cursor:
        surveys_in_period.append(survey_doc)
    
    # Get response trends
    response_trends = await get_response_trends(current_user, start_date)
    
    # Calculate daily/weekly trends
    engagement_trends = await calculate_engagement_trends(current_user, start_date)
    
    return {
        "period": period,
        "start_date": start_date.isoformat(),
        "end_date": datetime.utcnow().isoformat(),
        "surveys_created": len(surveys_in_period),
        "response_trends": response_trends,
        "engagement_trends": engagement_trends
    }

@router.get("/insights-summary")
async def get_insights_summary(
    current_user: User = Depends(get_current_active_user)
):
    """Get summary of all AI insights across user's surveys"""
    
    # Get all insights for user's surveys
    surveys_collection = get_surveys_collection()
    
    if current_user.role == "admin":
        surveys_cursor = surveys_collection.find({})
    else:
        surveys_cursor = surveys_collection.find({"created_by": ObjectId(current_user.id)})
    
    survey_ids = []
    async for survey_doc in surveys_cursor:
        survey_ids.append(survey_doc["_id"])
    
    # Get insights for these surveys
    insights_collection = get_ai_insights_collection()
    insights_cursor = insights_collection.find({"survey_id": {"$in": survey_ids}})
    insights = []
    async for insight_doc in insights_cursor:
        insights.append(insight_doc)
    
    # Aggregate insights
    summary = aggregate_insights(insights)
    
    return {
        "total_surveys_with_insights": len(insights),
        "insights_summary": summary,
        "generated_at": datetime.utcnow().isoformat()
    }

async def generate_comprehensive_analytics(survey_doc: dict, responses: list) -> dict:
    """Generate comprehensive analytics for a survey"""
    
    total_responses = len(responses)
    completed_responses = len([r for r in responses if r.get("is_completed", True)])
    completion_rate = (completed_responses / total_responses * 100) if total_responses > 0 else 0
    
    # Time analytics
    response_times = [r.get("time_spent_seconds", 0) for r in responses if r.get("time_spent_seconds")]
    avg_time = sum(response_times) / len(response_times) if response_times else 0
    
    # Device analytics
    device_breakdown = defaultdict(int)
    for response in responses:
        device_info = response.get("device_info", {})
        device_type = device_info.get("type", "unknown")
        device_breakdown[device_type] += 1
    
    # Question analytics
    question_analytics = []
    sections = survey_doc.get("sections", [])
    for section in sections:
        questions = section.get("questions", [])
        for question in questions:
            question_id = question.get("question_id")
            analytics = await analyze_question_responses(survey_doc, question_id, responses)
            question_analytics.append(analytics)
    
    # Timeline analytics
    timeline_data = await generate_timeline_analytics(responses)
    
    return {
        "survey_id": str(survey_doc["_id"]),
        "survey_title": survey_doc.get("title"),
        "overview": {
            "total_responses": total_responses,
            "completed_responses": completed_responses,
            "completion_rate": round(completion_rate, 1),
            "average_time_seconds": round(avg_time, 1),
            "drop_off_rate": round(100 - completion_rate, 1)
        },
        "device_breakdown": dict(device_breakdown),
        "question_analytics": question_analytics,
        "timeline": timeline_data,
        "generated_at": datetime.utcnow().isoformat()
    }

async def analyze_question_responses(survey_doc: dict, question_id: int, responses: list) -> dict:
    """Analyze responses for a specific question"""
    
    # Find the question
    question = None
    sections = survey_doc.get("sections", [])
    for section in sections:
        questions = section.get("questions", [])
        for q in questions:
            if q.get("question_id") == question_id:
                question = q
                break
        if question:
            break
    
    if not question:
        return {"error": "Question not found"}
    
    # Extract answers for this question
    answers = []
    for response in responses:
        response_answers = response.get("responses", [])
        for ra in response_answers:
            if ra.get("question_id") == question_id:
                answers.append(ra.get("answer"))
    
    total_responses = len([a for a in answers if a is not None])
    skip_rate = ((len(responses) - total_responses) / len(responses) * 100) if responses else 0
    
    question_type = question.get("type", "text")
    analytics = {
        "question_id": question_id,
        "question_text": question.get("text", ""),
        "question_type": question_type,
        "total_responses": total_responses,
        "skip_rate": round(skip_rate, 1)
    }
    
    # Type-specific analysis
    if question_type in ["mcq", "multiple_choice", "checkboxes"]:
        distribution = defaultdict(int)
        for answer in answers:
            if isinstance(answer, list):
                for a in answer:
                    distribution[str(a)] += 1
            elif answer is not None:
                distribution[str(answer)] += 1
        
        analytics["distribution"] = dict(distribution)
        analytics["most_common"] = max(distribution.items(), key=lambda x: x[1]) if distribution else None
    
    elif question_type in ["rating", "rating_star", "rating_nps"]:
        numeric_answers = [a for a in answers if isinstance(a, (int, float))]
        if numeric_answers:
            analytics["statistics"] = {
                "average": round(sum(numeric_answers) / len(numeric_answers), 2),
                "min": min(numeric_answers),
                "max": max(numeric_answers),
                "median": sorted(numeric_answers)[len(numeric_answers) // 2]
            }
    
    elif question_type in ["text", "paragraph"]:
        text_answers = [str(a) for a in answers if isinstance(a, str) and a.strip()]
        if text_answers:
            # Word count analysis
            word_counts = [len(answer.split()) for answer in text_answers]
            analytics["text_analysis"] = {
                "average_words": round(sum(word_counts) / len(word_counts), 1),
                "total_words": sum(word_counts),
                "longest_response": max(text_answers, key=len) if text_answers else "",
                "shortest_response": min(text_answers, key=len) if text_answers else ""
            }
    
    return analytics

async def get_recent_activity(current_user: User) -> list:
    """Get recent activity for the user"""
    
    # This would typically query activity logs
    # For now, return mock data
    return [
        {
            "type": "survey_created",
            "title": "New survey created",
            "timestamp": datetime.utcnow().isoformat(),
            "survey_id": "recent_survey_1"
        },
        {
            "type": "response_received",
            "title": "New response received",
            "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
            "survey_id": "recent_survey_2"
        }
    ]

async def get_response_trends(current_user: User, start_date: datetime) -> dict:
    """Get response trends over time"""
    
    # This would aggregate responses by date
    # For now, return mock trend data
    dates = []
    counts = []
    
    for i in range(30):  # Last 30 days
        date = start_date + timedelta(days=i)
        dates.append(date.strftime("%Y-%m-%d"))
        counts.append(5 + i % 20)  # Mock data
    
    return {
        "dates": dates,
        "response_counts": counts
    }

async def calculate_engagement_trends(current_user: User, start_date: datetime) -> dict:
    """Calculate engagement trends"""
    
    # Mock engagement metrics
    return {
        "daily_engagement": [65 + i % 20 for i in range(30)],
        "peak_hours": [10, 14, 16, 20],  # Hours of peak activity
        "device_trends": {
            "desktop": 45,
            "mobile": 35,
            "tablet": 20
        }
    }

async def generate_timeline_analytics(responses: list) -> dict:
    """Generate timeline analytics from responses"""
    
    if not responses:
        return {"dates": [], "counts": []}
    
    # Group responses by date
    date_counts = defaultdict(int)
    for response in responses:
        date_str = response.get("submitted_at", "").split("T")[0]
        if date_str:
            date_counts[date_str] += 1
    
    # Sort by date
    sorted_dates = sorted(date_counts.items())
    
    return {
        "dates": [date for date, count in sorted_dates],
        "counts": [count for date, count in sorted_dates],
        "peak_day": max(sorted_dates, key=lambda x: x[1]) if sorted_dates else None
    }

def aggregate_insights(insights: list) -> dict:
    """Aggregate insights across multiple surveys"""
    
    if not insights:
        return {"total_themes": 0, "common_sentiments": {}, "top_recommendations": []}
    
    # Aggregate themes
    all_themes = []
    all_sentiments = []
    all_recommendations = []
    
    for insight in insights:
        themes = insight.get("themes", [])
        sentiments = insight.get("sentiment", {})
        recommendations = insight.get("recommendations", [])
        
        all_themes.extend([t.get("name") for t in themes])
        all_sentiments.extend(list(sentiments.get("themes", {}).values()))
        all_recommendations.extend([r.get("action") for r in recommendations])
    
    # Find most common
    theme_counts = Counter(all_themes)
    sentiment_counts = Counter(all_sentiments)
    recommendation_counts = Counter(all_recommendations)
    
    return {
        "total_themes": len(all_themes),
        "top_themes": theme_counts.most_common(5),
        "sentiment_breakdown": dict(sentiment_counts),
        "top_recommendations": recommendation_counts.most_common(5),
        "overall_sentiment": sentiment_counts.most_common(1)[0] if sentiment_counts else "Neutral"
    }
