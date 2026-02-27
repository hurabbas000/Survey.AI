import httpx
import jwt
from typing import Optional, Dict, Any
from bson import ObjectId
import os
from datetime import datetime, timedelta

class OAuthService:
    """Service for handling OAuth authentication with Google and Microsoft"""
    
    def __init__(self):
        self.google_client_id = os.getenv("GOOGLE_CLIENT_ID")
        self.google_client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
        self.microsoft_client_id = os.getenv("MICROSOFT_CLIENT_ID")
        self.microsoft_client_secret = os.getenv("MICROSOFT_CLIENT_SECRET")
        self.redirect_uri = os.getenv("OAUTH_REDIRECT_URI", "http://localhost:3000/auth/callback")
    
    async def get_google_auth_url(self, state: str = None) -> str:
        """Generate Google OAuth authorization URL"""
        params = {
            "client_id": self.google_client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "state": state or "google_state"
        }
        
        base_url = "https://accounts.google.com/o/oauth2/v2/auth"
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{base_url}?{query_string}"
    
    async def exchange_google_code(self, code: str) -> Dict[str, Any]:
        """Exchange Google authorization code for tokens"""
        token_url = "https://oauth2.googleapis.com/token"
        
        data = {
            "code": code,
            "client_id": self.google_client_id,
            "client_secret": self.google_client_secret,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            
            if response.status_code != 200:
                raise Exception(f"Google token exchange failed: {response.text}")
            
            tokens = response.json()
            
            # Get user info with ID token
            id_token = tokens.get("id_token")
            if id_token:
                user_info = self.decode_google_id_token(id_token)
                return {
                    "provider": "google",
                    "tokens": tokens,
                    "user_info": user_info
                }
            
            # Fallback: get user info from API
            user_info = await self.get_google_user_info(tokens.get("access_token"))
            return {
                "provider": "google",
                "tokens": tokens,
                "user_info": user_info
            }
    
    def decode_google_id_token(self, id_token: str) -> Dict[str, Any]:
        """Decode Google ID token (simplified - in production, verify signature)"""
        try:
            # In production, verify the signature with Google's public keys
            payload = jwt.decode(id_token, options={"verify_signature": False})
            return {
                "id": payload.get("sub"),
                "email": payload.get("email"),
                "name": payload.get("name"),
                "picture": payload.get("picture"),
                "email_verified": payload.get("email_verified", False)
            }
        except Exception as e:
            print(f"Error decoding Google ID token: {e}")
            return {}
    
    async def get_google_user_info(self, access_token: str) -> Dict[str, Any]:
        """Get user info from Google API"""
        user_info_url = "https://www.googleapis.com/oauth2/v2/userinfo"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                user_info_url,
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if response.status_code == 200:
                return response.json()
            
            return {}
    
    async def get_microsoft_auth_url(self, state: str = None) -> str:
        """Generate Microsoft OAuth authorization URL"""
        params = {
            "client_id": self.microsoft_client_id,
            "response_type": "code",
            "redirect_uri": self.redirect_uri,
            "scope": "openid email profile",
            "response_mode": "query",
            "state": state or "microsoft_state"
        }
        
        base_url = "https://login.microsoftonline.com/common/oauth2/v2.0/authorize"
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{base_url}?{query_string}"
    
    async def exchange_microsoft_code(self, code: str) -> Dict[str, Any]:
        """Exchange Microsoft authorization code for tokens"""
        token_url = "https://login.microsoftonline.com/common/oauth2/v2.0/token"
        
        data = {
            "code": code,
            "client_id": self.microsoft_client_id,
            "client_secret": self.microsoft_client_secret,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            
            if response.status_code != 200:
                raise Exception(f"Microsoft token exchange failed: {response.text}")
            
            tokens = response.json()
            
            # Get user info
            user_info = await self.get_microsoft_user_info(tokens.get("access_token"))
            
            return {
                "provider": "microsoft",
                "tokens": tokens,
                "user_info": user_info
            }
    
    async def get_microsoft_user_info(self, access_token: str) -> Dict[str, Any]:
        """Get user info from Microsoft Graph API"""
        user_info_url = "https://graph.microsoft.com/v1.0/me"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                user_info_url,
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if response.status_code == 200:
                user_data = response.json()
                return {
                    "id": user_data.get("id"),
                    "email": user_data.get("mail") or user_data.get("userPrincipalName"),
                    "name": user_data.get("displayName"),
                    "picture": None, # Microsoft requires separate call for profile photo
                    "email_verified": True
                }
            
            return {}
    
    def create_provider_id(self, provider: str, user_id: str) -> str:
        """Create a unique provider ID"""
        return f"{provider}|{user_id}"
    
    async def validate_state(self, state: str, provider: str) -> bool:
        """Validate OAuth state parameter (simplified)"""
        # In production, use secure session-based state validation
        return state and provider in state

# Global OAuth service instance
oauth_service = OAuthService()
