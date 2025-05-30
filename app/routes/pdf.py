# from fastapi import APIRouter, UploadFile, File, Depends, Form, HTTPException, Request,Response
# from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
# from app.database import get_db
# from app.auth_util import get_current_active_user
# from app.models.user import User
# from app.models.invoices import UploadedFile
# from sqlalchemy.orm import Session
# import shutil
# import os
# from fastapi.templating import Jinja2Templates
# import base64

# from io import BytesIO
# from PIL import Image
# import fitz  # PyMuPDF
# from fastapi import APIRouter, Request
# from fastapi.responses import JSONResponse

# from datetime import datetime
# from uuid import uuid4



# router = APIRouter()
# templates = Jinja2Templates(directory="app/templates")

# UPLOAD_DIR = "uploads"
# SIGNATURE_DIR = "signatures"
# os.makedirs(SIGNATURE_DIR, exist_ok=True)
# os.makedirs(UPLOAD_DIR, exist_ok=True)


# # @router.post("/upload-pdf/")
# # async def upload_pdf(
# #     file: UploadFile = File(...),
# #     db: Session = Depends(get_db),
# #     current_user: User = Depends(get_current_active_user)):
    
# #     if file.content_type != "application/pdf":
# #         raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
# #     os.makedirs(UPLOAD_DIR, exist_ok=True)
# #     file_location = os.path.join(UPLOAD_DIR, file.filename)
    
# #     with open(file_location, "wb") as buffer:
# #         shutil.copyfileobj(file.file, buffer)
    
# #     # Optionally, save file metadata to the database here
    
# #     return {"filename": file.filename, "message": "PDF uploaded successfully."}





# # @router.post("/upload-pdf/")
# # async def upload_pdf(
# #     file: UploadFile = File(...),
# #     db: Session = Depends(get_db),
# #     current_user: User = Depends(get_current_active_user)
# # ):
# #     if file.content_type != "application/pdf":
# #         raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

# #     os.makedirs(UPLOAD_DIR, exist_ok=True)
# #     file_location = os.path.join(UPLOAD_DIR, file.filename)

# #     with open(file_location, "wb") as buffer:
# #         shutil.copyfileobj(file.file, buffer)

# #     # Save metadata to DB
# #     uploaded_file = UploadedFile(
# #         filename=file.filename,
# #         filepath=file_location,
# #         owner_id=current_user.id
# #     )
# #     db.add(uploaded_file)
# #     db.commit()

# #     return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)


# @router.post("/upload-pdf/")
# async def upload_pdf(
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user),
# ):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

#     os.makedirs(UPLOAD_DIR, exist_ok=True)
#     file_location = os.path.join(UPLOAD_DIR, file.filename)

#     with open(file_location, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     # ✅ Save file metadata to DB
#     uploaded_file = UploadedFile(
#         filename=file.filename,
#         upload_time=datetime.utcnow(),
#         filepath=file_location,  # ✅ corrected name
#         owner_id=current_user.id,
#     )
#     db.add(uploaded_file)
#     db.commit()
#     db.refresh(uploaded_file)

#     # Redirect to dashboard (optional)
#     return RedirectResponse(url="/dashboard", status_code=302)



# # @router.get("/dashboard", response_class=HTMLResponse)
# # async def get_dashboard(request: Request):
# #     files = os.listdir(UPLOAD_DIR)
# #     return templates.TemplateResponse("dashboard.html", {"request": request, "files": files})



# @router.get("/dashboard", response_class=HTMLResponse)
# async def get_dashboard(
#     request: Request,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user),
# ):
#     files = db.query(UploadedFile).filter_by(owner_id=current_user.id).order_by(UploadedFile.upload_time.desc()).all()
#     return templates.TemplateResponse("dashboard.html", {"request": request, "files": files})


# @router.get("/sign/{filename}", response_class=HTMLResponse)
# async def sign_document(request: Request, filename: str, current_user: User = Depends(get_current_active_user)):
#     return templates.TemplateResponse("sign.html", {"request": request, "filename": filename  })



# @router.get("/get-pdf/{filename}")
# async def get_pdf(filename: str):
#     file_path = os.path.join(UPLOAD_DIR, filename)
#     if not os.path.exists(file_path):
#         raise HTTPException(status_code=404, detail="File not found")

#     return FileResponse(
#         path=file_path,
#         media_type="application/pdf",
#         filename=filename,
#         headers={"Content-Disposition": f'inline; filename="{filename}"'}
#     )



# # @router.post("/save-signature/")
# # async def save_signature(filename: str = Form(...), signature_data: str = Form(...), current_user: User = Depends(get_current_active_user)):
# #     try:
# #         # Remove the data URL prefix
# #         header, encoded = signature_data.split(",", 1)
# #         data = base64.b64decode(encoded)
# #         signature_path = os.path.join(SIGNATURE_DIR, f"{filename}_signature.png")
# #         with open(signature_path, "wb") as f:
# #             f.write(data)
# #         return {"message": "Signature saved successfully.", "signature_path": signature_path}
# #     except Exception as e:
# #         raise HTTPException(status_code=400, detail="Failed to save signature.")




# @router.post("/save-signature/")
# async def save_signature(
#     data: dict,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     filename = data.get("filename")
#     signature_data_url = data.get("signature_data")

#     if not filename or not signature_data_url:
#         return JSONResponse(status_code=400, content={"message": "Missing data"})

#     # Extract signature
#     header, encoded = signature_data_url.split(",", 1)
#     signature_bytes = base64.b64decode(encoded)
#     signature_image = Image.open(BytesIO(signature_bytes)).resize((150, 50))

#     # Generate unique signed filename
#     timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
#     signed_filename = f"{current_user.username}_{timestamp}_{uuid4().hex[:6]}_signed.pdf"
#     signed_pdf_path = os.path.join(UPLOAD_DIR, signed_filename)

#     # Open and sign PDF
#     pdf_path = os.path.join(UPLOAD_DIR, filename)
#     doc = fitz.open(pdf_path)
#     page = doc[-1]

#     # Add signature image
#     img_bytes = BytesIO()
#     signature_image.save(img_bytes, format="PNG")
#     img_bytes.seek(0)

#     page_width = page.rect.width
#     page_height = page.rect.height
#     x = (page_width - 150) / 2
#     y = page_height - 70
#     page.insert_image(fitz.Rect(x, y, x + 150, y + 50), stream=img_bytes.getvalue())

#     # Add footer text (username + date)
#     page.insert_text(
#         fitz.Point(x, y + 55),
#         f"Signed by {current_user.username} on {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
#         fontsize=8,
#         fontname="helv",
#         color=(0, 0, 0)
#     )

#     # Optional: Add header (e.g., "SIGNED DOCUMENT")
#     page.insert_text(
#         fitz.Point(page_width / 2 - 50, 30),
#         "SIGNED DOCUMENT",
#         fontsize=12,
#         fontname="helv",
#         color=(1, 0, 0)
#     )

#     doc.save(signed_pdf_path)
#     doc.close()

#     # Log to DB if needed (e.g., signed_files table)
#     # new_record = SignedFile(filename=signed_filename, user_id=current_user.id, timestamp=timestamp)
#     # db.add(new_record)
#     # db.commit()

#     return {"message": "Signed and saved", "signed_file": signed_filename}

    


# # @router.post("/save-signature/")
# # async def save_signature(data: dict):
# #     filename = data.get("filename")
# #     signature_data_url = data.get("signature_data")

# #     if not filename or not signature_data_url:
# #         return JSONResponse(status_code=400, content={"message": "Missing data"})

# #     # Extract base64 content from data URL
# #     header, encoded = signature_data_url.split(",", 1)
# #     signature_bytes = base64.b64decode(encoded)

# #     # Convert to PIL image
# #     signature_image = Image.open(BytesIO(signature_bytes))

# #     # Open PDF file
# #     pdf_path = os.path.join(UPLOAD_DIR, filename)
# #     signed_pdf_path = os.path.join(UPLOAD_DIR, f"signed-{filename}")

# #     doc = fitz.open(pdf_path)
# #     page = doc[-1]  # Use the last page

# #     # Resize and convert signature to pixmap
# #     signature_image = signature_image.resize((150, 50))  # Adjust size if needed
# #     img_bytes_io = BytesIO()
# #     signature_image.save(img_bytes_io, format="PNG")
# #     img_bytes_io.seek(0)

# #     # Insert signature at bottom center of the page
# #     rect = page.rect
# #     x = (rect.width - 150) / 2
# #     y = rect.height - 100  # 100 px from bottom
# #     page.insert_image(
# #         fitz.Rect(x, y, x + 150, y + 50),
# #         stream=img_bytes_io.getvalue()
# #     )

# #     # Save new PDF
# #     doc.save(signed_pdf_path)
# #     doc.close()

# #     return {"message": "Signature saved and applied", "signed_file": f"signed-{filename}"}

# @router.get("/logout")
# async def logout(response: Response):
#     response = RedirectResponse(url="/login", status_code=302)
#     response.delete_cookie("access_token")
#     return response

#--------------------------------------------------------------------------



from fastapi import APIRouter, UploadFile, File, Depends, Form, HTTPException, Request,Response
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from app.database import get_db
from app.auth_util import get_current_active_user
from app.models.user import User
from app.models.invoices import UploadedFile, SignedFile
from sqlalchemy.orm import Session
import shutil
import aiofiles
import os
from fastapi.templating import Jinja2Templates
import base64
from io import BytesIO
from PIL import Image
import fitz  # PyMuPDF
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from starlette.routing import Mount

UPLOAD_DIR = Path("./uploads")
SIGNATURE_DIR = Path("./signatures")
os.makedirs(SIGNATURE_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.post("/upload-pdf/")
async def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_location = os.path.join(UPLOAD_DIR, file.filename)

    # with open(file_location, "wb") as buffer:
    #     shutil.copyfileobj(file.file, buffer)
    async with aiofiles.open(file_location, "wb") as buffer:
        await buffer.write(await file.read())

    # ✅ Save file metadata to DB
    uploaded_file = UploadedFile(
        filename=file.filename,
        upload_time=datetime.utcnow(),
        filepath=file_location,  # ✅ corrected name
        owner_id=current_user.id,
    )
    print(f"[UPLOAD] File saved: {uploaded_file.filename}")

    uploaded_file_check = db.query(UploadedFile).filter_by(filename=file.filename).first()
    print(f"[DEBUG] Uploaded File in DB: {uploaded_file_check}")

    db.add(uploaded_file)
    db.commit()
    db.refresh(uploaded_file)

    # Redirect to dashboard (optional)
    # return RedirectResponse(url="/dashboard", status_code=302)
    # Instead of direct redirection, consider returning a JSON response:
    return {"message": "Upload successful", "redirect": "/dashboard"}



@router.get("/test-debug")
async def test_debug():
    print("TEST DEBUG PRINT - THIS SHOULD APPEAR IN CONSOLE")
    return {"message": "Debug test successful"}

# @router.post("/upload-pdf/")
# async def upload_pdf(
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_active_user),
# ):
#     print(f"[DEBUG] current_user.id: {current_user.id}")  

#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

#     os.makedirs(UPLOAD_DIR, exist_ok=True)
#     file_location = os.path.join(UPLOAD_DIR, file.filename)

#     # Save file asynchronously
#     try:
#         async with aiofiles.open(file_location, "wb") as buffer:
#             await buffer.write(await file.read())
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"File saving failed: {str(e)}")
# INSERT INTO uploaded_files (filename,filepath, upload_time, owner_id) VALUES ("moussa.pdf", "/uploads/moussa.pdf", CURRENT_TIMESTAMP, 3)

#     print(f"filename: {file.filename}, file_location:  {file_location}, upload_time: {datetime.utcnow()},  userId: {current_user.id}",  )
#     # Create UploadedFile instance
#     uploaded_file = UploadedFile(
#         filename=file.filename,
#         filepath=file_location,
#         upload_time=datetime.utcnow(),
#         owner_id=current_user.id,
#     )

#     try:
#         db.add(uploaded_file)
#         db.flush()  # ✅ Forces SQLAlchemy to send the INSERT command
#         db.commit()
#         db.refresh(uploaded_file)
    

#         print(f"[DEBUG] File saved and committed to DB: {uploaded_file.filename}")

#     except Exception as e:
#         db.rollback()  # ✅ Ensures partial commits don't stay in memory
#         print(f"[ERROR] DB Commit Failed: {e}")
#         raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

#         # Add to DB
#     return {"message": "Upload successful", "redirect": "/dashboard"}


# @router.post("/upload-pdf/")
# async def upload_pdf(
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_active_user),
# ):
#     print(f"[DEBUG] current_user.id: {current_user.id}")
#     print(f"[DEBUG] DB Session: {db}")  # Verify session

#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

#     os.makedirs(UPLOAD_DIR, exist_ok=True)
#     file_location = os.path.join(UPLOAD_DIR, file.filename)

#     # Save file
#     try:
#         async with aiofiles.open(file_location, "wb") as buffer:
#             await buffer.write(await file.read())
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"File saving failed: {str(e)}")

#     # Debug print
#     print(f"[DEBUG] Creating UploadedFile instance...")
    
#     # Create UploadedFile instance
#     uploaded_file = UploadedFile(
#         filename=file.filename,
#         filepath=file_location,
#         upload_time=datetime.utcnow(),
#         owner_id=current_user.id,
#     )

#     try:
#         print(f"[DEBUG] Before add - File ID: {getattr(uploaded_file, 'id', 'NOT SET')}")
#         db.add(uploaded_file)
#         print(f"[DEBUG] After add - File ID: {getattr(uploaded_file, 'id', 'NOT SET')}")
#         db.flush()
#         print(f"[DEBUG] After flush - File ID: {uploaded_file.id}")  # Should show generated ID
        
#         db.commit()
#         db.refresh(uploaded_file)
#         print(f"[DEBUG] After commit - Full record: {uploaded_file.__dict__}")

#     except Exception as e:
#         db.rollback()
#         print(f"[ERROR] DB Commit Failed - Type: {type(e)}, Args: {e.args}")
#         raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

#     return {"message": "Upload successful", "redirect": "/dashboard"}


@router.get("/test-db")
def test_db(db: Session = Depends(get_db)):
    files = db.query(UploadedFile).all()
    return {"count": len(files)}


@router.get("/dashboard", response_class=HTMLResponse)
async def get_dashboard(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    print("This is the user: " + current_user.username)
    files = db.query(UploadedFile).filter_by(owner_id=current_user.id).order_by(UploadedFile.upload_time.desc()).all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "files": files})


@router.get("/sign/{filename}", response_class=HTMLResponse)
async def sign_document(request: Request, filename: str, current_user: User = Depends(get_current_active_user)):
    return templates.TemplateResponse("sign.html", {"request": request, "filename": filename  })



@router.get("/get-pdf/{filename}")
async def get_pdf(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=filename,
        headers={"Content-Disposition": f'inline; filename="{filename}"'}
    )



@router.post("/save-signature/")
async def save_signature(
    data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    filename = data.get("filename")
    signature_data_url = data.get("signature_data")

    if not filename or not signature_data_url:
        return JSONResponse(status_code=400, content={"message": "Missing data"})

    # Extract signature
    header, encoded = signature_data_url.split(",", 1)
    signature_bytes = base64.b64decode(encoded)
    signature_image = Image.open(BytesIO(signature_bytes)).resize((150, 50))

    # Generate unique signed filename
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    signed_filename = f"{current_user.username}_{timestamp}_{uuid4().hex[:6]}_signed.pdf"
    signed_pdf_path = os.path.join(UPLOAD_DIR, signed_filename)


    # Open and sign PDF
    pdf_path = os.path.join(UPLOAD_DIR, filename)
    doc = fitz.open(pdf_path)
    page = doc[-1]

    # Add signature image
    img_bytes = BytesIO()
    signature_image.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    page_width = page.rect.width
    page_height = page.rect.height
    x = (page_width - 150) / 2
    y = page_height - 70
    page.insert_image(fitz.Rect(x, y, x + 150, y + 50), stream=img_bytes.getvalue())

    # Add footer text (username + date)
    page.insert_text(
        fitz.Point(x, y + 55),
        f"Signed by {current_user.username} on {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        fontsize=8,
        fontname="helv",
        color=(0, 0, 0)
    )

    # Optional: Add header (e.g., "SIGNED DOCUMENT")
    page.insert_text(
        fitz.Point(page_width / 2 - 50, 30),
        "SIGNED DOCUMENT",
        fontsize=12,
        fontname="helv",
        color=(1, 0, 0)
    )

    doc.save(signed_pdf_path)
    doc.close()

    # # Log to DB if needed (e.g., signed_files table)
    # new_record = SignedFile(filename=signed_filename, user_id=current_user.id, timestamp=timestamp)
    # db.add(new_record)
    # db.commit()

    return {"message": "Signed and saved", "signed_file": signed_filename}

    

@router.get("/logout")
async def logout(response: Response):
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("access_token")
    return response



# # Add this after all route registrations
# print("Registered routes:")
# for route in router.routes:
#     print(f"{route.path} ({', '.join(route.methods)})")


# Add this AFTER all route registrations
print("\n=== PDF Routes ===")
for route in router.routes:
    if hasattr(route, "methods"):
        print(f"{route.path} ({', '.join(route.methods)})")
    elif isinstance(route, Mount):
        print(f"[MOUNT] {route.path} -> {route.name}")
print("=======================\n")