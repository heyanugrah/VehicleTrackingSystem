import jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from security.schemas import  schema
from fastapi import FastAPI, Depends, HTTPException, status, APIRouter
from sqlalchemy.orm import Session
from database import engine, get_db
from  security.models import security_model
from  security.services.security_service import get_password_hash, verify_password, create_access_token, SECRET_KEY, ALGORITHM

router = APIRouter(tags=["Security"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@router.post("/register", response_model=schema.User)
def register_user(user: schema.UserCreate, db: Session = Depends(get_db)):

    """Register a new user directly into PostgreSQL."""
    db_user = (db.query(security_model.DBUser)
               .filter(security_model.DBUser.username == user.username)
               .first())

    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")

    hashed_password = get_password_hash(user.password)
    new_user = security_model.DBUser(
        username=user.username,
        email=user.email,
        role=user.role,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/token", response_model=schema.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Verify credentials against PostgreSQL
    user = db.query(security_model.DBUser).filter(security_model.DBUser.username == form_data.username).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except jwt.InvalidTokenError:
        raise credentials_exception

    # Fetch user from PostgreSQL
    user = (db.query(security_model.DBUser)
            .filter(security_model.DBUser.username == username)
            .first())

    if user is None:
        raise credentials_exception
    return user


class RoleChecker:
    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles

    def __call__(self, user: schema.User = Depends(get_current_user)):
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission"
            )
        return user



require_admin = RoleChecker(["admin"])
require_user = RoleChecker(["user"])


#Roles based API access
@router.get("/admin/dashboard")
async def admin_dashboard(current_user: security_model.DBUser = Depends(require_admin)):
    return {"message": f"Welcome Admin {current_user.username}!"}


@router.get("/user/dashboard")
async def admin_dashboard(current_user: security_model.DBUser = Depends(require_user)):
    return {"message": f"Welcome User {current_user.username}!"}