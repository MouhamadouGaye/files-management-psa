from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr
from typing import List
#This for adding signature
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io


conf = ConnectionConfig(
    MAIL_USERNAME="MGaye",
    MAIL_PASSWORD="fiwrnbmsnwpitzxq",
    MAIL_FROM="your_email@example.com",
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_TLS=True,
    MAIL_SSL=False,
    USE_CREDENTIALS=True
)

async def send_email(subject: str, recipients: List[EmailStr], body: str):
    message = MessageSchema(
        subject=subject,
        recipients=recipients,
        body=body,
        subtype="html"
    )
    fm = FastMail(conf)
    await fm.send_message(message)



async def send_invoice_email(email: EmailStr, subject: str, body: str):
    message = MessageSchema(
        subject=subject,
        recipients=[email],
        body=body,
        subtype="html"
    )
    fm = FastMail(conf)
    await fm.send_message(message)



def add_signature_to_pdf(pdf_path: str, signature_image_path: str, output_path: str):
    # Create a PDF with the signature image
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.drawImage(signature_image_path, x=100, y=100, width=200, height=50)  # Adjust position and size as needed
    can.save()
    packet.seek(0)
    
    # Read the existing PDF and the signature PDF
    existing_pdf = PdfReader(pdf_path)
    signature_pdf = PdfReader(packet)
    output = PdfWriter()
    
    # Merge the signature PDF onto the existing PDF
    for page_number in range(len(existing_pdf.pages)):
        page = existing_pdf.pages[page_number]
        if page_number < len(signature_pdf.pages):
            signature_page = signature_pdf.pages[0]
            page.merge_page(signature_page)
        output.add_page(page)
    
    # Write the output PDF
    with open(output_path, "wb") as outputStream:
        output.write(outputStream)
