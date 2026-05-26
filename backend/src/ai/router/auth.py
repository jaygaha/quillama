from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from src.database import engine
from src.models import User
from src.schemas import UserRegister, UserLogin, UserRead, Token, Logout
from src.auth import get_password_hash, create_access_token, authenticate_user, get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=Token)
async def register(user_register: UserRegister):
    with Session(engine) as session:
        # check if user already exists
        existing_user = session.exec(
            select(User).where(
                (User.username == user_register.username) |
                (User.email == user_register.email)
            )
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already exists"
            )
            
        # create user
        hashed_password = get_password_hash(user_register.password)
        user = User(
            username=user_register.username,
            password_hash=hashed_password,
            display_name=user_register.display_name or user_register.username,
            email=user_register.email,
            role="user",
            settings={
                "theme": "dark",
                "default_model": "gemma4:e4b",
                "show_token_count": True
            }
        )

        session.add(user)
        session.commit()
        session.refresh(user)

        # Generate token
        access_token = create_access_token(data={"sub": user.username})
        return Token(
            access_token=access_token,
            token_type="bearer",
            user=UserRead.model_validate(user)
        )
    
        
@router.post("/login", response_model=Token)
async def login(user_login: UserLogin):
    user = authenticate_user(user_login.username, user_login.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserRead.model_validate(user)
    )
        

@router.post("/logout", response_model=Logout)
async def logout(user: User = Depends(get_current_user)):
    return {"message": "Logout successful"}
