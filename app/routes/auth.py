# # from fastapi import APIRouter, Request, Form
# # from fastapi.responses import HTMLResponse
# # from fastapi.templating import Jinja2Templates

# # from fastapi import APIRouter, Depends, HTTPException, status, Form
# # from fastapi.security import OAuth2PasswordRequestForm
# # from sqlalchemy.orm import Session
# # from app import auth

# # from datetime import timedelta

# # router = APIRouter()
# # templates = Jinja2Templates(directory="app/templates")


# # from datetime import timedelta

# # router = APIRouter()

# # @router.post("/token")
# # async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(auth.get_db)):
# #     user = auth.authenticate_user(db, form_data.username, form_data.password)
# #     if not user:
# #         raise HTTPException(status_code=400, detail="Incorrect username or password")
# #     access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
# #     access_token = auth.create_access_token(data={"sub": user.username}, expires_delta=access_token_expires)
# #     return {"access_token": access_token, "token_type": "bearer"}


# # @router.get("/login", response_class=HTMLResponse)
# # async def login_get(request: Request):
# #     return templates.TemplateResponse("login.html", {"request": request})

# # @router.post("/login")
# # async def login_post(username: str = Form(...), password: str = Form(...)):
# #     # Implement authentication logic
# #     return {"message": "Login successful"}



# from fastapi import APIRouter, Request, Form, Depends, HTTPException, status
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates
# from fastapi.security import OAuth2PasswordRequestForm
# from sqlalchemy.orm import Session

# from app import auth_util  # Make sure app/auth.py exists and does not conflict with this file
# from app.database import get_db  # Properly import your DB session function
# from app.auth_util import require_role
# from app.models.user import Role

# from datetime import timedelta

# router = APIRouter()

# templates = Jinja2Templates(directory="app/templates")


# @router.post("/token")
# async def login_for_access_token(
#     form_data: OAuth2PasswordRequestForm = Depends(),
#     db: Session = Depends(get_db)
# ):
#     user = auth_util.authenticate_user(db, form_data.username, form_data.password)
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Incorrect username or password"
#         )
#     access_token_expires = timedelta(minutes=auth_util.ACCESS_TOKEN_EXPIRE_MINUTES)
#     access_token = auth_util.create_access_token(
#         data={"sub": user.username},
#         expires_delta=access_token_expires
#     )
#     return {"access_token": access_token, "token_type": "bearer"}


# @router.get("/login", response_class=HTMLResponse)
# async def login_get(request: Request):
#     return templates.TemplateResponse("login.html", {"request": request})


# @router.post("/login")
# async def login_post(
#     username: str = Form(...),
#     password: str = Form(...),
#     db: Session = Depends(get_db)
# ):
#     user = auth_util.authenticate_user(db, username, password)
#     if not user:
#         raise HTTPException(status_code=400, detail="Invalid credentials")
#     # Optionally redirect or return session/cookie logic here
#     return {"message": f"Welcome {user.username}!"}



# @router.get("/admin/dashboard")
# def read_admin_dashboard(current_user =Depends(require_role(Role.admin))):
#     return {"message": "Welcome to the admin dashboard"}


from fastapi import APIRouter, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.routing import Mount
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from fastapi.responses import RedirectResponse
from app.config import settings
from app import auth_util
from app.database import get_db
from app.auth_util import require_role, get_password_hash
from app.models.user import User, Role
from enum import Enum
from fastapi.responses import RedirectResponse
from jose import jwt
from datetime import timedelta

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


class Role(str, Enum):
    user = "user"
    admin = "admin"

@router.post("/register")
async def register_user(
    username: str = Form(...),
    password: str = Form(...),
    email: str = Form(...),
    role: Role = Form(Role.user),  # Default role is "user"
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already taken")

    hashed_password = get_password_hash(password)
    new_user = User(
        username=username,
        email=email,
        hashed_password=hashed_password,
        role=role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": f"User {username} registered successfully!"}



@router.get("/register", response_class=HTMLResponse)
async def register_get(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@router.post("/token")
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = auth_util.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect username or password"
        )
    access_token_expires = timedelta(minutes=auth_util.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth_util.create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


# @router.post("/login")
# async def login_post(
#     username: str = Form(...),
#     password: str = Form(...),
#     db: Session = Depends(get_db)
# ):
#     user = auth_util.authenticate_user(db, username, password)
#     if not user:
#         raise HTTPException(status_code=400, detail="Invalid credentials")
#     return {"message": f"Welcome {user.username}!"}



# @router.post("/login")
# async def login_post(
#     username: str = Form(...),
#     password: str = Form(...),
#     db: Session = Depends(get_db)
# ):
#     user = auth_util.authenticate_user(db, username, password)
#     if not user:
#         raise HTTPException(status_code=400, detail="Invalid credentials")
#     response = RedirectResponse(url="/dashboard", status_code=302)
#     return response




@router.post("/login")
async def login_post(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = auth_util.authenticate_user(db, username, password)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    # ✅ Generate JWT token
    access_token = jwt.encode(
        {"sub": user.username},  # You can add expiry if desired
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    # ✅ Create redirect response
    response = RedirectResponse(url="/dashboard", status_code=302)

    # ✅ Set the token as an HTTP-only cookie
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        secure=False,        # Set to True in production (HTTPS)
        samesite="lax"       # Adjust based on deployment
    )

    return response





@router.get("/admin/dashboard")
def read_admin_dashboard(current_user=Depends(require_role(Role.admin))):
    return {"message": "Welcome to the admin dashboard"}



# # Add this after all route registrations
# print("Registered routes:")
# for route in router.routes:
#     print(f"{route.path} ({', '.join(route.methods)})")



# Add this AFTER all route registrations
print("\n=== Auth Routes ===")
for route in router.routes:
    if hasattr(route, "methods"):
        print(f"{route.path} ({', '.join(route.methods)})")
    elif isinstance(route, Mount):
        print(f"[MOUNT] {route.path} -> {route.name}")
print("=======================\n")