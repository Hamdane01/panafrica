from datetime import datetime, timedelta
from typing import Optional
import random
import string
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, Header, status, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.utils.config import settings
import os
from app.utils.config import settings
from app.utils.token_invalidation import TokenType

def load_private_key():
    with open(settings.PRIVATE_KEY_PATH, "r") as f:
        return f.read()

def load_public_key():
    with open(settings.PUBLIC_KEY_PATH, "r") as f:
        return f.read()

private_key = load_private_key()  # Load the private key
public_key = load_public_key()    # Load the public key

# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Algorithm for JWT
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS


# In-memory token blacklist
blacklisted_tokens = set()

#####################
# Security Utilities #
#####################

def configure_security(app: FastAPI):
    """
    Configure security features such as CORS.
    """
    # Setup CORS
    origins = settings.CORS_ORIGINS.split(",")
    
    # Add localhost variants if not present (as requested)
    requested_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    for origin in requested_origins:
        if origin not in origins:
            origins.append(origin)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["Content-Disposition"],
    )

    # If needed, set up additional middleware or security features here.

#####################
# Password Utilities #
#####################

def get_password_hash(password: str) -> str:
    """
    Hash a plain-text password using bcrypt.

    Args:
        password (str): The plain-text password.

    Returns:
        str: The hashed password.
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify that the provided plain-text password matches the hashed password.

    Args:
        plain_password (str): The plain-text password.
        hashed_password (str): The hashed password from the database.

    Returns:
        bool: True if passwords match, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)

###################
# JWT Authentication #
###################

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a new JWT access token.

    Args:
        data (dict): The data to encode into the JWT token (typically includes user ID).
        expires_delta (Optional[timedelta]): The expiration time for the access token.

    Returns:
        str: The encoded JWT token.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})  # Add expiration time to the token payload
    return jwt.encode(to_encode, private_key, algorithm=ALGORITHM)

def create_refresh_token(data: dict) -> str:
    """
    Create a new JWT refresh token.

    Args:
        data (dict): The data to encode into the refresh token (typically includes user ID).

    Returns:
        str: The encoded JWT refresh token (long-lived token).
    """
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)  # Set longer expiration
    to_encode = data.copy()
    to_encode.update({"exp": expire})  # Add expiration time to the refresh token payload
    return jwt.encode(to_encode, private_key, algorithm=ALGORITHM)

def logout(token: str) -> str:
    """
    Logs out a user by invalidating the provided JWT token.

    Args:
        token (str): The JWT token to blacklist and invalidate.

    Returns:
        str: Confirmation message indicating successful logout.

    Raises:
        HTTPException: If the token is expired or invalid.

    Usage:
        Call this function to log out a user by blacklisting their current token.
    """
    try:
        # Import here to avoid circular imports
        from app.utils.token_invalidation import invalidate_token
        
        # Decode the token to extract its payload
        payload = jwt.decode(token, public_key, algorithms=[ALGORITHM])
        
        # Get the expiration time from the token payload
        exp = payload.get("exp")
        
        # Check if the token is already expired
        if exp and datetime.utcfromtimestamp(exp) < datetime.utcnow():
            raise HTTPException(status_code=401, detail="Token already expired")

        # Invalidate the token in Redis
        success = invalidate_token(token, reason="user_logout")
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to invalidate token")
        
        # Also add to in-memory blacklist for backward compatibility
        blacklisted_tokens.add(token)
        
        return "User successfully logged out."

    except jwt.JWTError as e:
        # Handle invalid token scenarios
        raise HTTPException(status_code=400, detail=f"Invalid token: {str(e)}")
    
    
def verify_access_token(token: str):

    """
    Verify and decode the provided JWT token.

    Args:
        token (str): The JWT token to verify.
        token_type (str): Type of token ("access", "refresh", "verification", "reset_password").

    Returns:
        dict: The decoded token data if the token is valid.

    Raises:
        HTTPException: Raised if the token is invalid or expired.
    """
    try:
        # Import here to avoid circular imports
        from app.utils.token_invalidation import is_token_blacklisted, is_user_blacklisted
        
        # Check if token is in the in-memory blacklist (legacy check)
        if token in blacklisted_tokens:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been invalidated",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
        # Check if token is blacklisted in Redis with the specified token type
        if is_token_blacklisted(token, token_type=TokenType.ACCESS):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"{'access'.capitalize()} token has been invalidated",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Decode the JWT token using the public key and algorithm
        payload = jwt.decode(token, public_key, algorithms=[ALGORITHM])
        
        # Get the expiration time from the token payload
        exp = payload.get("exp")
        
        # Check if the token is already expired
        if exp and datetime.utcfromtimestamp(exp) < datetime.utcnow():
            raise HTTPException(status_code=401, detail="Token already expired")
        
        user_id: str = payload.get("sub")  # Extract the user ID from the "sub" field
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
            
        return payload
    except JWTError:
        # Raise an HTTP 401 Unauthorized if the token is invalid or expired
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
      
def get_info_token(token: str):
    
    # Decode the JWT token using the public key and algorithm
    payload = jwt.decode(token, public_key, algorithms=[ALGORITHM])

    return payload
  

def generate_password(length=12):
    characters = string.ascii_letters + string.digits+ string.punctuation
    password = ''.join(random.choice(characters) for _ in range(length))
    return password

def verify_token(token: str):
    """
    Verify the JWT token using the public key.
    """
    try:
        return jwt.decode(token, public_key, algorithms=["RS256"])
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.JWTError:
        raise ValueError("Invalid token")

def sessionJwtAccessToken(authorization: str = Header(...)):
    """
    Dépendance qui extrait et valide le token JWT depuis l'en-tête Authorization.
    Renvoie le token décodé ou lève une exception HTTP 401 en cas d'erreur.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Format d'Authorization invalide. Attendu: Bearer <token>"
        )
    token = authorization[len("Bearer "):]
    try:
        payload = jwt.decode(token, public_key, algorithms=[ALGORITHM])
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token d'authentification invalide"
        )
    return token  # ou vous pouvez renvoyer payload si vous souhaitez disposer des infos du user

