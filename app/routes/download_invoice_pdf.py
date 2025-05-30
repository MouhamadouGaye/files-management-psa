from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.models.invoices import Invoice, InvoiceItem  # Make sure this import is correct
from app.database import get_db
from app.utils.generate_invoice import generate_invoice_html

router = APIRouter()

# @router.get("/invoices/{invoice_id}/pdf", response_class=HTMLResponse)
# def download_invoice_pdf(invoice_id: int, db: Session = Depends(get_db)):
#     # Load invoice + items
#     invoice = db.query(Invoice).options(joinedload(Invoice.items)).filter(Invoice.id == invoice_id).first()

#     if not invoice:
#         raise HTTPException(status_code=404, detail="Invoice not found")

#     # Start HTML
#     html_content = f"""
#     <html>
#     <head>
#         <meta charset="utf-8">
#         <title>Invoice #{invoice.id}</title>
#         <style>
#             body {{
#                 font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
#                 margin: 40px;
#                 color: #333;
#             }}
#             .invoice-box {{
#                 max-width: 800px;
#                 margin: auto;
#                 border: 1px solid #eee;
#                 padding: 30px;
#                 box-shadow: 0 0 10px rgba(0, 0, 0, 0.15);
#                 line-height: 24px;
#                 font-size: 16px;
#             }}
#             h1 {{
#                 font-size: 36px;
#                 color: #333;
#             }}
#             .details, .contract {{
#                 margin-top: 20px;
#             }}
#             .details p {{
#                 margin: 4px 0;
#             }}
#             .contract {{
#                 border-top: 1px solid #ccc;
#                 padding-top: 15px;
#             }}
#             .label {{
#                 font-weight: bold;
#                 width: 150px;
#                 display: inline-block;
#             }}
#             table {{
#                 width: 100%;
#                 border-collapse: collapse;
#                 margin-top: 20px;
#             }}
#             table, th, td {{
#                 border: 1px solid #ccc;
#             }}
#             th, td {{
#                 padding: 8px;
#                 text-align: left;
#             }}
#             .total-row td {{
#                 font-weight: bold;
#             }}
#         </style>
#     </head>
#     <body>
#         <div class="invoice-box">
#             <h1>Invoice #{invoice.id}</h1>

#             <div class="details">
#                 <p><span class="label">Client:</span> {invoice.client_name} ({invoice.client_email})</p>
#                 <p><span class="label">Due Date:</span> {invoice.due_date.strftime('%Y-%m-%d') if invoice.due_date else 'N/A'}</p>
#                 <p><span class="label">Status:</span> {invoice.status.value.capitalize()}</p>
#             </div>

#             <h2 style="margin-top: 30px;">Items</h2>
#             <table>
#                 <tr>
#                     <th>Description</th>
#                     <th>Quantity</th>
#                     <th>Unit Price</th>
#                     <th>Total</th>
#                 </tr>
#     """

#     invoice_total = 0

#     for item in invoice.items:
#         item_total = item.quantity * item.unit_price
#         invoice_total += item_total
#         html_content += f"""
#             <tr>
#                 <td>{item.description}</td>
#                 <td>{item.quantity}</td>
#                 <td>${item.unit_price:.2f}</td>
#                 <td>${item_total:.2f}</td>
#             </tr>
#         """

        


#     html_content += f"""
#             <tr class="total-row">
#                 <td colspan="3">Total</td>
#                 <td>${invoice_total:.2f}</td>
#             </tr>
#         </table>

#         <div class="contract">
#             <h2>Contract Details</h2>
#             <p>{invoice.contract_text or "No contract details provided."}</p>
#         </div>
#     </div>
#     """

#     html_content += f"""
#     <form action="/invoices/{invoice.id}/send" method="post">
#         <div style="text-align: center; margin-top: 30px;">
#             <button type="submit"
#                 style="background-color: #2563eb; color: white; padding: 10px 20px; font-size: 16px; border-radius: 5px; border: none; cursor: pointer;">
#                 ✉️ Send Invoice to Client
#             </button>
#         </div>
#     </form>
#     """

#     """
    
# </body>
# </html>
#     """

#     return HTMLResponse(content=html_content)

@router.get("/invoices/{invoice_id}/pdf", response_class=HTMLResponse)
def download_invoice_pdf(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).options(joinedload(Invoice.items)).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    html = generate_invoice_html(invoice)
    return HTMLResponse(content=html)