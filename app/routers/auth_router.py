from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from app import schemas, auth, database, models
import traceback
import logging
from sqlalchemy.exc import IntegrityError

# Setup logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Removed test and debug endpoints; diagnostics will be logged inside /signup

@router.post("/signup")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user with detailed debug logs."""
    steps_completed = []
    try:
        steps_completed.append("Received signup request")
        logger.info(f"Signup request for: {user.email}")
        
        steps_completed.append("Checking existing email")
        existing_user = db.query(models.User).filter(
            models.User.email == user.email
        ).first()
        
        if existing_user:
            logger.warning(f"Email already exists: {user.email}")
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )
        
        steps_completed.append("Checking existing username")
        existing_username = db.query(models.User).filter(
            models.User.username == user.username
        ).first()
        if existing_username:
            logger.warning(f"Username already exists: {user.username}")
            raise HTTPException(
                status_code=400,
                detail="Username already taken"
            )
        
        steps_completed.append("Hashing password")
        hashed_password = auth.hash_password(user.password)
        logger.debug("Password hashing complete")
        
        steps_completed.append("Creating user model")
        db_user = models.User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_password
        )
        
        steps_completed.append("Adding to session")
        db.add(db_user)
        
        steps_completed.append("Committing transaction")
        db.commit()
        
        steps_completed.append("Refreshing instance")
        db.refresh(db_user)
        logger.info(f"User created with ID: {db_user.id}")
        
        steps_completed.append("Creating JWT token")
        access_token = auth.create_access_token(data={"sub": db_user.email})
        
        steps_completed.append("Signup complete")
        return {
            "id": db_user.id,
            "username": db_user.username,
            "email": db_user.email,
            "access_token": access_token,
            "token_type": "bearer"
        }
        
    except HTTPException:
        # Re-raise after logging steps for visibility
        logger.error(f"Signup failed (HTTPException). Steps completed: {steps_completed}")
        raise
    except IntegrityError as ie:
        db.rollback()
        logger.error(f"IntegrityError during signup: {ie}. Steps completed: {steps_completed}")
        raise HTTPException(status_code=400, detail="Email or username already exists")
    except Exception as e:
        db.rollback()
        logger.error(f"Signup error: {type(e).__name__}: {str(e)}")
        logger.error(f"Steps completed before failure: {steps_completed}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    """Login and get access token"""
    try:
        logger.info(f"Login attempt for: {user.email}")
        
        db_user = db.query(models.User).filter(
            models.User.email == user.email
        ).first()
        
        if not db_user:
            logger.warning(f"User not found: {user.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        if not auth.verify_password(user.password, db_user.hashed_password):
            logger.warning(f"Invalid password for: {user.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        token = auth.create_access_token({"sub": db_user.email})
        logger.info(f"Login successful for: {user.email}")
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": db_user.id,
                "username": db_user.username,
                "email": db_user.email
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {type(e).__name__}: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Login failed: {str(e)}"
        )