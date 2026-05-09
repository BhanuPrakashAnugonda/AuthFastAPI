import token

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import create_access_token, create_refresh_token, verify_token
from app.models.user import RefreshToken
from app.schemas.user import UserCreate, UserLogin, UserResponse
from app.services.user_service import authenticate_user, create_user
from app.api.deps import get_db

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user.email, user.password)

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = authenticate_user(db, user.email, user.password)

    if not db_user:
        return {"error": "Invalid credentials"}

    token = create_access_token({"sub": db_user.email})
    refresh_token = create_refresh_token({"sub": db_user.email})

    print(f"Generated refresh token: {refresh_token}")  # Debugging line
    print(user.email)
    db_refresh_token = RefreshToken(
        user_email=user.email,
        token=refresh_token
    )
    db.add(db_refresh_token)
    db.commit()
    print(refresh_token)
    return {
        "access_token": token,
        "refresh_token": refresh_token
    }

@router.post("/logout")
def logout(refresh_token: str, session: Session = Depends(get_db)):
    token_entry = session.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if token_entry:
        session.delete(token_entry)
        session.commit()
    # In a real application, you would handle token blacklisting here
    return {"message": "Logged out successfully"}

@router.post("/refresh")
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    try:
        payload = verify_token(refresh_token, expected_type="refresh")
        email = payload.get("sub")
        token_entry = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
        if not token_entry:
            raise HTTPException(status_code=401, detail="Refresh token not found")
        
        db.delete(token_entry)
        db.commit()

        new_access_token = create_access_token({"sub": email})
        new_refresh_token = create_refresh_token({"sub": email})

        new_token_entry = RefreshToken(
                user_email=email,
                token=new_refresh_token
            )
        
        db.add(new_token_entry)
        db.commit()

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")