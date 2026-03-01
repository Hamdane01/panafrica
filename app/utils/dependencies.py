from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from security import verify_token
from jose import JWTError

# Define the token URL for OAuth2 (your login endpoint)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Dependency to get the current user from the JWT token. This validates the token and
    returns the username stored inside the token if the token is valid.
    
    :param token: JWT access token provided by the client.
    :return: Username stored inside the token.
    """
    try:
        payload = verify_token(token)
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
