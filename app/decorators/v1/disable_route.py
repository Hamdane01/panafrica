import functools
from fastapi import HTTPException, status
from typing import Callable, Any
import logging # Optional: For logging access attempts

# Optional: Configure a logger if you want to know when disabled routes are hit
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

def disable_route(
    status_code: int = status.HTTP_404_NOT_FOUND,
    detail: str = "This endpoint is currently disabled or not found."
):
    """
    Decorator factory to disable a route (endpoint).

    When applied to a route handler function, it prevents the original
    function from being executed and instead raises an HTTPException
    with the specified status code and detail message.

    Args:
        status_code (int): The HTTP status code to return.
                           Defaults to 404 (Not Found).
                           Consider 405 (Method Not Allowed) or 403 (Forbidden)
                           depending on the desired semantics.
        detail (str): The detail message for the HTTPException.
                      Defaults to "This endpoint is currently disabled or not found."

    Returns:
        Callable: The actual decorator that wraps the function.
    """
    def decorator(func: Callable[..., Any]):
        """The actual decorator that wraps the target function."""

        # Use functools.wraps to preserve metadata like the function name,
        # docstring, etc., which is useful for debugging and documentation.
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            """
            The replacement function that gets called instead of the original.
            It immediately raises the HTTPException.
            It's defined as `async` to work correctly with FastAPI's async handlers.
            """
            # Optional: Log the attempt to access the disabled route
            # logger.warning(
            #    f"Access attempt to disabled route '{func.__name__}' "
            #    f"at path (if available in context, otherwise use route info)."
            # )

            # Raise the specified exception
            raise HTTPException(status_code=status_code, detail=detail)

        # Return the wrapper function, which will replace the original 'func'
        return wrapper

    # The outer function returns the 'decorator' function
    return decorator
