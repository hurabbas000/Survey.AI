from fastapi import APIRouter, HTTPException, status, Query, Response
from fastapi.responses import RedirectResponse
from typing import Optional
from models import User, UserInDB, AuthProvider, Token
from auth import create_access_token, get_user_by_email, get_user_by_provider_id
from database import get_users_collection
from services.oauth_service import oauth_service
from bson import ObjectId
import json

router = APIRouter()

@router.get("/google")
async def google_login():
    """Initiate Google OAuth login"""
    try:
        auth_url = await oauth_service.get_google_auth_url()
        return RedirectResponse(url=auth_url)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initiate Google OAuth: {str(e)}"
        )

@router.get("/google/callback")
async def google_callback(
    code: str = Query(...),
    state: Optional[str] = Query(None)
):
    """Handle Google OAuth callback"""
    try:
        # Validate state (simplified)
        if not await oauth_service.validate_state(state, "google"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid state parameter"
            )
        
        # Exchange code for tokens and get user info
        auth_data = await oauth_service.exchange_google_code(code)
        user_info = auth_data["user_info"]
        
        if not user_info.get("email"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user information from Google"
            )
        
        # Create or get user
        provider_id = oauth_service.create_provider_id("google", user_info["id"])
        user = await get_user_by_provider_id(provider_id)
        
        if not user:
            # Check if user exists with this email
            existing_user = await get_user_by_email(user_info["email"])
            if existing_user:
                # Link OAuth to existing account
                users_collection = get_users_collection()
                await users_collection.update_one(
                    {"_id": ObjectId(existing_user.id)},
                    {
                        "$set": {
                            "auth_provider": AuthProvider.GOOGLE,
                            "provider_id": provider_id,
                            "picture_url": user_info.get("picture"),
                            "email_verified": user_info.get("email_verified", False),
                            "updated_at": ObjectId()
                        }
                    }
                )
                user = existing_user
            else:
                # Create new user
                user_in_db = UserInDB(
                    email=user_info["email"],
                    name=user_info.get("name", ""),
                    role="respondent",
                    auth_provider=AuthProvider.GOOGLE,
                    provider_id=provider_id,
                    picture_url=user_info.get("picture"),
                    email_verified=user_info.get("email_verified", False)
                )
                
                users_collection = get_users_collection()
                result = await users_collection.insert_one(user_in_db.dict(by_alias=True))
                user = UserInDB(**{**user_in_db.dict(), "id": result.inserted_id})
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.email, "user_id": str(user.id)}
        )
        
        # Redirect to frontend with token
        redirect_url = f"http://localhost:3000/auth/success?token={access_token}"
        return RedirectResponse(url=redirect_url)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Google OAuth callback failed: {str(e)}"
        )

@router.get("/microsoft")
async def microsoft_login():
    """Initiate Microsoft OAuth login"""
    try:
        auth_url = await oauth_service.get_microsoft_auth_url()
        return RedirectResponse(url=auth_url)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initiate Microsoft OAuth: {str(e)}"
        )

@router.get("/microsoft/callback")
async def microsoft_callback(
    code: str = Query(...),
    state: Optional[str] = Query(None)
):
    """Handle Microsoft OAuth callback"""
    try:
        # Validate state (simplified)
        if not await oauth_service.validate_state(state, "microsoft"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid state parameter"
            )
        
        # Exchange code for tokens and get user info
        auth_data = await oauth_service.exchange_microsoft_code(code)
        user_info = auth_data["user_info"]
        
        if not user_info.get("email"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user information from Microsoft"
            )
        
        # Create or get user
        provider_id = oauth_service.create_provider_id("microsoft", user_info["id"])
        user = await get_user_by_provider_id(provider_id)
        
        if not user:
            # Check if user exists with this email
            existing_user = await get_user_by_email(user_info["email"])
            if existing_user:
                # Link OAuth to existing account
                users_collection = get_users_collection()
                await users_collection.update_one(
                    {"_id": ObjectId(existing_user.id)},
                    {
                        "$set": {
                            "auth_provider": AuthProvider.MICROSOFT,
                            "provider_id": provider_id,
                            "picture_url": user_info.get("picture"),
                            "email_verified": user_info.get("email_verified", False),
                            "updated_at": ObjectId()
                        }
                    }
                )
                user = existing_user
            else:
                # Create new user
                user_in_db = UserInDB(
                    email=user_info["email"],
                    name=user_info.get("name", ""),
                    role="respondent",
                    auth_provider=AuthProvider.MICROSOFT,
                    provider_id=provider_id,
                    picture_url=user_info.get("picture"),
                    email_verified=user_info.get("email_verified", False)
                )
                
                users_collection = get_users_collection()
                result = await users_collection.insert_one(user_in_db.dict(by_alias=True))
                user = UserInDB(**{**user_in_db.dict(), "id": result.inserted_id})
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.email, "user_id": str(user.id)}
        )
        
        # Redirect to frontend with token
        redirect_url = f"http://localhost:3000/auth/success?token={access_token}"
        return RedirectResponse(url=redirect_url)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Microsoft OAuth callback failed: {str(e)}"
        )

@router.get("/success")
async def auth_success():
    """OAuth success endpoint for frontend"""
    return {"message": "Authentication successful"}

@router.get("/error")
async def auth_error():
    """OAuth error endpoint for frontend"""
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Authentication failed"
    )
