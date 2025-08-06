#THE MAIN  IN  app/main.py
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse,JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.routes import auth, invoices, pdf, download_invoice_pdf, send_invoice
from .database import engine, Base, get_db
from app.models import user  # Import all models
import os
import shutil
from pathlib import Path
import uuid
import base64
from starlette.routing import Mount


UPLOAD_DIR = Path("./uploads")

Base.metadata.create_all(bind=engine)

from fastapi import Depends
from sqlalchemy.orm import Session

app = FastAPI()


# Templates
templates = Jinja2Templates(directory="app/templates")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ✅ Add CORS middleware configuration here
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000"],  # Change this to your frontend domain if deployed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def debug_middleware(request: Request, call_next):
    print(f"INCOMING REQUEST: {request.method} {request.url}")
    response = await call_next(request)
    print(f"RESPONSE STATUS: {response.status_code}")
    return response

# If you're using multiple origins (e.g., for local and production), you can set:
# allow_origins=["http://localhost:3000", "https://yourdomain.com"]


# Include routers
app.include_router(auth.router)
app.include_router(invoices.router)
app.include_router(pdf.router)
app.include_router(download_invoice_pdf.router)
app.include_router(send_invoice.router)



@app.get("/users/")
def read_users(db: Session = Depends(get_db)):
    users = db.query(user.User).all()
    return users




# Add this AFTER all route registrations
print("\n=== Registered Routes ===")
for route in app.routes:
    if hasattr(route, "methods"):
        print(f"{route.path} ({', '.join(route.methods)})")
    elif isinstance(route, Mount):
        print(f"[MOUNT] {route.path} -> {route.name}")
print("=======================\n")