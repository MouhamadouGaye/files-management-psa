from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session, joinedload
from starlette.background import BackgroundTasks
from app.models.invoices import Invoice
from app.database import get_db
from app.utils.generate_invoice import generate_invoice_html
import pdfkit
import smtplib
from email.message import EmailMessage
from weasyprint import HTML
from email.message import EmailMessage



router = APIRouter()


# @router.post("/invoices/{invoice_id}/send")
# def send_invoice_to_client(invoice_id: int, db: Session = Depends(get_db)):
#     invoice = db.query(Invoice).options(joinedload(Invoice.items)).filter(Invoice.id == invoice_id).first()

#     if not invoice:
#         raise HTTPException(status_code=404, detail="Invoice not found")

#     # Render same HTML as in download_invoice_pdf
#     html = generate_invoice_html(invoice)

#     # Convert HTML to PDF (using pdfkit or alternative)
#     pdf = pdfkit.from_string(html, False)

#     # Send Email
#     msg = EmailMessage()
#     msg["Subject"] = f"Invoice #{invoice.id}"
#     msg["From"] = "mgayeeeeee@gmail.com"
#     msg["To"] = invoice.client_email
#     msg.set_content(f"Dear {invoice.client_name},\n\nPlease find attached Invoice #{invoice.id}.\n\nRegards.")

#     msg.add_attachment(pdf, maintype="application", subtype="pdf", filename=f"invoice_{invoice.id}.pdf")

#     # Send via Gmail SMTP
#     with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
#         smtp.login("mgayeeeeee@gmail.com", "YOUR_APP_PASSWORD")  # ⚠️ Use App Password, NOT your Gmail password!
#         smtp.send_message(msg)

#     return JSONResponse(content={"message": f"Invoice sent to {invoice.client_email}"})




@router.post("/invoices/{invoice_id}/send")
def send_invoice_to_client(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).options(joinedload(Invoice.items)).filter(Invoice.id == invoice_id).first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    # Render HTML from template
    html = generate_invoice_html(invoice)

    # Convert HTML to PDF using WeasyPrint
    pdf = HTML(string=html).write_pdf()

    # Compose the email
    msg = EmailMessage()
    msg["Subject"] = f"Invoice #{invoice.id}"
    msg["From"] = "mgayeeeeee@gmail.com"
    msg["To"] = invoice.client_email
    msg.set_content(f"Dear {invoice.client_name},\n\nPlease find attached Invoice #{invoice.id}.\n\nRegards.")

    msg.add_attachment(pdf, maintype="application", subtype="pdf", filename=f"invoice_{invoice.id}.pdf")

    # Send the email using Gmail SMTP
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login("mgayeeeeee@gmail.com", "fiwrnbmsnwpitzxq")  # Use an app password
        smtp.send_message(msg)

    # return JSONResponse(content={"message": f"Invoice sent to {invoice.client_email}"})
        return RedirectResponse(url="/invoices", status_code=302)
