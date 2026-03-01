"""
Token invalidation utilities for Redis.

This module provides functions to invalidate JWT tokens by storing them in Redis
with an expiration time matching the token's original expiration.
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, Union, Dict, Any
import json

from jose import jwt, JWTError
from app.utils.redis_config import get_redis_client
from app.utils.config import settings

# Prefixes for different types of tokens in Redis
TOKEN_BLACKLIST_PREFIX = "blacklisted_token:"
REFRESH_TOKEN_BLACKLIST_PREFIX = "blacklisted_refresh_token:"
ACCESS_TOKEN_BLACKLIST_PREFIX = "blacklisted_access_token:"
VERIFICATION_TOKEN_BLACKLIST_PREFIX = "blacklisted_verification_token:"
RESET_PASSWORD_TOKEN_BLACKLIST_PREFIX = "blacklisted_reset_token:"

class TokenType(Enum):
    ACCESS = "access"
    REFRESH = "refresh"
    VERIFICATION = "verification"
    RESET_PASSWORD = "reset_password"

def invalidate_token(token: str, token_type: TokenType = TokenType.ACCESS, reason: Optional[str] = None) -> bool:
    """
    Invalidate a JWT token by adding it to the Redis blacklist.
    
    Args:
        token (str): The JWT token to invalidate.
        token_type (str): Type of token ("access", "refresh", "verification", "reset_password").
        reason (Optional[str]): Optional reason for token invalidation.
        
    Returns:
        bool: True if token was successfully invalidated, False otherwise.
    """
    try:
        # Get Redis client
        redis_client = get_redis_client()
        
        # Decode token to get expiration time 
        from app.utils.security import public_key, ALGORITHM
        payload = jwt.decode(token, public_key, algorithms=[ALGORITHM])
        
        # Extract expiration timestamp
        exp = payload.get("exp")
        
        if not exp:
            return False
        
        # Calculate TTL in seconds (how long until token expires)
        expiration_time = datetime.utcfromtimestamp(exp)
        current_time = datetime.utcnow()
        
        # If token is already expired, no need to blacklist
        if current_time >= expiration_time:
            return True
        
        # Calculate seconds until expiration
        ttl = int((expiration_time - current_time).total_seconds())
        
        # Create blacklist entry with metadata
        blacklist_data = {
            "invalidated_at": datetime.utcnow().isoformat(),
            "reason": reason or "user_logout",
            "user_type": payload.get("type"),
            "user_id": payload.get("sub"),
            "token_type": payload.get("type", token_type)
        }
        
        # Determine the prefix based on token type
        prefix = TOKEN_BLACKLIST_PREFIX
        if token_type == TokenType.REFRESH:
            prefix = REFRESH_TOKEN_BLACKLIST_PREFIX
        elif token_type == TokenType.ACCESS:
            prefix = ACCESS_TOKEN_BLACKLIST_PREFIX
        elif token_type == TokenType.VERIFICATION:
            prefix = VERIFICATION_TOKEN_BLACKLIST_PREFIX
        elif token_type == TokenType.RESET_PASSWORD:
            prefix = RESET_PASSWORD_TOKEN_BLACKLIST_PREFIX
        
        # Store in Redis with appropriate prefix
        redis_key = f"{prefix}{token}"
        redis_client.setex(
            redis_key, 
            ttl, 
            json.dumps(blacklist_data)
        )
        print(f"Token blacklisted: {token}")
        return True
    except (JWTError, Exception) as e:
        # Log the error in a production environment
        print(f"Error invalidating token: {str(e)}")
        return False

def is_token_blacklisted(token: str, token_type: TokenType = TokenType.ACCESS) -> bool:
    """
    Check if a token is blacklisted in Redis.
    
    Args:
        token (str): The JWT token to check.
        token_type (str): Type of token ("access", "refresh", "verification", "reset_password").
        
    Returns:
        bool: True if token is blacklisted, False otherwise.
    """
    try:
        redis_client = get_redis_client()
        
        # Determine the prefix based on token type
        prefix = TOKEN_BLACKLIST_PREFIX
        if token_type == TokenType.REFRESH:
            prefix = REFRESH_TOKEN_BLACKLIST_PREFIX
        elif token_type == TokenType.ACCESS:
            prefix = ACCESS_TOKEN_BLACKLIST_PREFIX
        elif token_type == TokenType.VERIFICATION:
            prefix = VERIFICATION_TOKEN_BLACKLIST_PREFIX
        elif token_type == TokenType.RESET_PASSWORD:
            prefix = RESET_PASSWORD_TOKEN_BLACKLIST_PREFIX
            
        redis_key = f"{prefix}{token}"
        
        # Check if token exists in Redis blacklist
        return redis_client.exists(redis_key) == 1
    except Exception as e:
        # Log the error in a production environment
        print(f"Error checking token blacklist: {str(e)}")
        return False

def invalidate_all_user_tokens(user_id: Union[str, int], reason: Optional[str] = None) -> bool:
    """
    Invalidate all tokens for a specific user by setting a user-level blacklist flag.
    
    Args:
        user_id (Union[str, int]): The user ID whose tokens should be invalidated.
        reason (Optional[str]): Optional reason for token invalidation.
        
    Returns:
        bool: True if the user blacklist was set, False otherwise.
    """
    try:
        redis_client = get_redis_client()
        
        # Create a user-level blacklist entry
        # This will be checked during token verification
        user_blacklist_key = f"user_blacklisted:{user_id}"
        
        blacklist_data = {
            "invalidated_at": datetime.utcnow().isoformat(),
            "reason": reason or "security_measure",
        }
        
        # Set a long expiration (e.g., 30 days) to ensure all tokens are covered
        # This should be longer than your refresh token expiration
        ttl = 60 * 60 * 24 * 30  # 30 days in seconds
        
        redis_client.setex(
            user_blacklist_key,
            ttl,
            json.dumps(blacklist_data)
        )
        
        return True
    except Exception as e:
        # Log the error in a production environment
        print(f"Error invalidating user tokens: {str(e)}")
        return False

def is_user_blacklisted(user_id: Union[str, int]) -> bool:
    """
    Check if a user has been blacklisted (all tokens invalidated).
    
    Args:
        user_id (Union[str, int]): The user ID to check.
        
    Returns:
        bool: True if the user is blacklisted, False otherwise.
    """
    try:
        redis_client = get_redis_client()
        user_blacklist_key = f"user_blacklisted:{user_id}"
        
        # Check if user blacklist exists in Redis
        return redis_client.exists(user_blacklist_key) == 1
    except Exception as e:
        # Log the error in a production environment
        print(f"Error checking user blacklist: {str(e)}")
        return False

def clear_token_blacklist(token_type: Optional[str] = None) -> bool:
    """
    Clear all blacklisted tokens from Redis.
    This should be used with caution, typically only for maintenance purposes.
    
    Args:
        token_type (Optional[str]): Type of tokens to clear ("access", "refresh", "verification", "reset_password").
                                    If None, all token types will be cleared.
    
    Returns:
        bool: True if the operation was successful, False otherwise.
    """
    try:
        redis_client = get_redis_client()
        
        # Determine which patterns to clear based on token_type
        patterns = []
        if token_type is None or token_type == TokenType.ACCESS:
            patterns.append(f"{ACCESS_TOKEN_BLACKLIST_PREFIX}*")
        if token_type is None or token_type == TokenType.REFRESH:
            patterns.append(f"{REFRESH_TOKEN_BLACKLIST_PREFIX}*")
        if token_type is None or token_type == TokenType.VERIFICATION:
            patterns.append(f"{VERIFICATION_TOKEN_BLACKLIST_PREFIX}*")
        if token_type is None or token_type == TokenType.RESET_PASSWORD:
            patterns.append(f"{RESET_PASSWORD_TOKEN_BLACKLIST_PREFIX}*")
        
        # Clear all keys for each pattern
        for pattern in patterns:
            keys = redis_client.keys(pattern)
            if keys:
                # Delete all matching keys
                redis_client.delete(*keys)
        
        return True
    except Exception as e:
        # Log the error in a production environment
        print(f"Error clearing token blacklist: {str(e)}")
        return False
