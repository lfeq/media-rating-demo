from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.exc import IntegrityError
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.api.v1 import router_user, router_media_content, router_rating

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI()


@app.exception_handler(IntegrityError)
async def integrity_error_exception_handler(request: Request, exc: IntegrityError):
    """
    Catches and handles all SQLAlchemy IntegrityErrors globally.
    """
    await request.app.state.db_session.rollback()

    detail = "A database integrity error occurred."

    # You can customize messages based on the error
    error_message = str(exc.orig)

    if "rating_score_check" in error_message:
        detail = "Invalid score. Score must be between 1 and 5."
    elif "UNIQUE constraint failed" in error_message:
        # Example: "UNIQUE constraint failed: users.email"
        column = error_message.split(":")[-1].strip()
        detail = f"The value for '{column}' already exists and must be unique."
    elif "FOREIGN KEY constraint failed" in error_message:
        detail = "A related item does not exist."

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,  # 400 Bad Request
        content={"detail": detail},
    )


@app.exception_handler(IntegrityError)
async def integrity_error_exception_handler(request: Request, exc: IntegrityError):
    detail = "A database integrity error occurred."
    error_message = str(exc.orig)

    if "rating_score_check" in error_message:
        detail = "Invalid score. Score must be between 1 and 5."
    elif "UNIQUE constraint failed" in error_message:
        column = error_message.split(":")[-1].strip()
        detail = f"The value for '{column}' already exists and must be unique."
    elif "FOREIGN KEY constraint failed" in error_message:
        detail = "A related item (like user_id or media_id) does not exist."

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": detail},
    )


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


app.include_router(router_user.router, prefix="/api/v1")
app.include_router(router_media_content.router, prefix="/api/v1")
app.include_router(router_rating.router, prefix="/api/v1")
