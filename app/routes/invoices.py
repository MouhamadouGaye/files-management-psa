from fastapi import APIRouter, Depends, HTTPException, Request, templating, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session, joinedload

from app import auth_util 
from ..database import get_db
from fastapi import APIRouter, UploadFile, File, Depends
from app.models.invoices import InvoiceCreate, Invoice, InvoiceItem
from app.models.user import User
from app.auth_util import get_current_user, get_current_active_user 
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.database import get_db
from weasyprint import HTML
from fastapi.responses import StreamingResponse
from io import BytesIO
import os 
import shutil 
from datetime import datetime
from starlette.routing import Mount



UPLOAD_DIRECTORY = "./uploads"
templates = templating.Jinja2Templates(directory="app/templates")


router = APIRouter()
# Route Naming Convention - Consider prefixing routes by feature:
# router = APIRouter(prefix="/invoices", tags=["INVOICE"])



# @router.post("/invoices/", response_model=InvoiceCreate)
# async def create_invoice(
#     invoice: InvoiceCreate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_user)
# ):
#     new_invoice = Invoice(
#         title=invoice.title,
#         description=invoice.description,
#         amount=invoice.amount,
#         due_date=invoice.due_date,
#         user_id=current_user.id
#     )
#     db.add(new_invoice)
#     db.commit()
#     db.refresh(new_invoice)-----------------------------------------------------------

# @router.post("/invoices/")
# async def create_invoice(
#     title: str = Form(...),
#     client_email: str = Form(...),
#     client_name: str = Form(...),
#     contract_text: str = Form(...),
#     amount: int = Form(...),
#     due_date: str = Form(...),  # received as string
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user),
# ):

#     try:
#         parsed_due_date = datetime.strptime(due_date, "%Y-%m-%d")
#     except ValueError:
#         raise HTTPException(status_code=400, detail="Invalid due date format.")

#     new_invoice = Invoice(
#         title=title,
#         client_email=client_email,
#         client_name=client_name,
#         contract_text=contract_text,
#         amount=amount,
#         due_date=parsed_due_date,
#         user_id=current_user.id,
#     )
#     db.add(new_invoice)
#     db.commit()
#     db.refresh(new_invoice)

#     return RedirectResponse(url="/invoices", status_code=302)






# # routes.py

# @router.post("/invoices/")
# async def create_invoice(request: Request, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
#     form = await request.form()

#     invoice = Invoice(
#         title=form["title"],
#         client_name=form["client_name"],
#         client_email=form["client_email"],
#         amount=0,  # Will calculate below
#         due_date=form["due_date"],
#         contract_text=form["contract_text"],
#         status=form["status"],
#         user_id=current_user.id
#     )
#     db.add(invoice)
#     db.commit()
#     db.refresh(invoice)

#     total = 0
#     for i in range(3):  # adjust based on number of inputs rendered
#         desc = form.get(f"description_{i}")
#         qty = form.get(f"quantity_{i}")
#         price = form.get(f"unit_price_{i}")
#         if desc and qty and price:
#             item = InvoiceItem(
#                 invoice_id=invoice.id,
#                 description=desc,
#                 quantity=int(qty),
#                 unit_price=float(price)
#             )
#             total += item.quantity * item.unit_price
#             db.add(item)

#     invoice.amount = total
#     db.commit()
#     return RedirectResponse("/invoices", status_code=302)




# @router.post("/invoices/")
# async def create_invoice(request: Request, db: 
#                          Session = Depends(get_db),
#                          current_user: User = Depends(get_current_active_user),  # ✅ Add this
# ):
#     form = await request.form()

#     # Parse base invoice fields
#     title = form.get("title")
#     client_name = form.get("client_name")
#     client_email = form.get("client_email")
#     # amount = float(form.get("amount"))
#     due_date = form.get("due_date")
#     status = form.get("status")
#     contract_text = form.get("contract_text")

#     # ✅ Extract line items from form
#     items = []
#     for key in form.keys():
#         if key.startswith("description_"):
#             i = key.split("_")[1]
#             description = form.get(f"description_{i}")
#             quantity = form.get(f"quantity_{i}")
#             unit_price = form.get(f"unit_price_{i}")
#             if description and quantity and unit_price:
#                 items.append({
#                     "description": description,
#                     "quantity": int(quantity),
#                     "unit_price": float(unit_price)
#                 })

#     # ✅ Create and store the invoice
#     new_invoice = Invoice(
#         title=title,
#         client_name=client_name,
#         client_email=client_email,
#         # amount=amount,
#         due_date=due_date,
#         status=status,
#         contract_text=contract_text,
#         user_id=current_user.id,  # replace with actual user if you use auth
#     )
#     db.add(new_invoice)
#     db.commit()
#     db.refresh(new_invoice)

#     # ✅ Add items to DB (if using a separate Item model)
#     for item in items:
#         db_item = InvoiceItem(
#             invoice_id=new_invoice.id,
#             description=item["description"],
#             quantity=item["quantity"],
#             unit_price=item["unit_price"]
#         )
#         db.add(db_item)

#     db.commit()

#     return RedirectResponse(url="/invoices", status_code=302)
#####@ THIS ONE ABOVE CAN STORE EVERY ITEM WITHOUT THE AMOUNT, YOU NEED TO DELETE THE AMOUNT IN THE invoices.html


@router.post("/invoices/")
async def create_invoice(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    form = await request.form()

    # Parse base invoice fields
    title = form.get("title") 
    client_name = form.get("client_name")
    client_email = form.get("client_email")
    due_date = form.get("due_date")
    status = form.get("status")
    contract_text = form.get("contract_text")

    # ✅ Extract line items and calculate total amount
    items = []
    total_amount = 0.0
    for key in form.keys():
        if key.startswith("description_"):
            i = key.split("_")[1]
            description = form.get(f"description_{i}")
            quantity = form.get(f"quantity_{i}")
            unit_price = form.get(f"unit_price_{i}")
            if description and quantity and unit_price:
                quantity_val = int(quantity)
                unit_price_val = float(unit_price)
                total_amount += quantity_val * unit_price_val
                items.append({
                    "description": description,
                    "quantity": quantity_val,
                    "unit_price": unit_price_val
                })

    # ✅ Create and store the invoice with total amount
    new_invoice = Invoice(
        title=title,
        client_name=client_name,
        client_email=client_email,
        amount=total_amount,  # ✅ Store computed amount
        due_date=due_date,
        status=status,
        contract_text=contract_text,
        user_id=current_user.id,
    )
    db.add(new_invoice)
    db.commit()
    db.refresh(new_invoice)

    # ✅ Store line items
    for item in items:
        db_item = InvoiceItem(
            invoice_id=new_invoice.id,
            description=item["description"],
            quantity=item["quantity"],
            unit_price=item["unit_price"]
        )
        db.add(db_item)

    db.commit()

    return RedirectResponse(url="/invoices", status_code=302)



# @router.get("/invoices/")
# def read_invoices(skip: int = 0, limit: int = 10, db: Session = Depends(auth_util.get_db), current_user: User = Depends(auth_util.get_current_active_user)):
#     return db.query(Invoice).filter(Invoice.user_id == current_user.id).offset(skip).limit(limit).all()


@router.get("/invoices/", response_class=HTMLResponse)
async def get_invoice_dashboard(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    invoices = (
        db.query(Invoice)
        .filter(Invoice.user_id == current_user.id)
        .order_by(Invoice.created_at.desc())
        .all()
    )
    print(f"this is the current_user: {current_user.id}")
    return templates.TemplateResponse(
        "invoices.html", {"request": request, "invoices": invoices}
    )




# @router.get("/invoices/{invoice_id}/pdf")
# def download_invoice_pdf(invoice_id: int, db: Session = Depends(get_db)):
#     invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()

#     if not invoice:
#         raise HTTPException(status_code=404, detail="Invoice not found")

#     # ✅ Render invoice as HTML
#     html_content = f"""
#                 <html>
#                 <head>
#                     <meta charset="utf-8">
#                     <title>Invoice #{invoice.id}</title>
#                     <style>
#                         body {{
#                             font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
#                             margin: 40px;
#                             color: #333;
#                         }}
#                         .invoice-box {{
#                             max-width: 800px;
#                             margin: auto;
#                             border: 1px solid #eee;
#                             padding: 30px;
#                             box-shadow: 0 0 10px rgba(0, 0, 0, 0.15);
#                             line-height: 24px;
#                             font-size: 16px;
#                         }}
#                         h1 {{
#                             font-size: 36px;
#                             color: #333;
#                         }}
#                         .details, .contract {{
#                             margin-top: 20px;
#                         }}
#                         .details p {{
#                             margin: 4px 0;
#                         }}
#                         .contract {{
#                             border-top: 1px solid #ccc;
#                             padding-top: 15px;
#                         }}
#                         .label {{
#                             font-weight: bold;
#                             width: 150px;
#                             display: inline-block;
#                         }}
#                     </style>
#                 </head>
#                 <body>
#                     <div class="invoice-box">
#                         <h1>Invoice #{invoice.id}</h1>

#                         <div class="details">
#                             <p><span class="label">Client:</span> {invoice.client_name} ({invoice.client_email})</p>
#                             <p><span class="label">Amount:</span> ${invoice.amount}</p>
#                             <p><span class="label">Due Date:</span> {invoice.due_date.strftime('%Y-%m-%d') if invoice.due_date else 'N/A'}</p>
#                             <p><span class="label">Status:</span> {invoice.status.value.capitalize()}</p>
#                         </div>

#                         <div class="contract">
#                             <h2>Contract Details</h2>
#                             <p>{invoice.contract_text or "No contract details provided."}</p>
#                         </div>
#                     </div>
#                 </body>
#                 </html>
#                 """


#     # ✅ Generate PDF in memory
#     pdf_buffer = BytesIO()
#     HTML(string=html_content).write_pdf(pdf_buffer)
#     pdf_buffer.seek(0)

#     return StreamingResponse(
#         pdf_buffer,
#         media_type="application/pdf",
#         headers={"Content-Disposition": f"inline; filename=invoice_{invoice.id}.pdf"}
#     )   this works well. I only need to delete the InvoiceModel (db) and the relationship between the invoice and the user and uncomment this for a single producr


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

#     # Line items
#     grand_total = 0
#     for item in invoice.items:
#         item_total = item.quantity * item.unit_price
#         grand_total += item_total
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
#                 <td>${grand_total:.2f}</td>
#             </tr>
#         </table>

#         <div class="contract">
#             <h2>Contract Details</h2>
#             <p>{invoice.contract_text or "No contract details provided."}</p>
#         </div>
#     </div>
# </body>
# </html>
#     """

    
#     pdf_buffer = BytesIO()
#     HTML(string=html_content).write_pdf(pdf_buffer)
#     pdf_buffer.seek(0)

#     return StreamingResponse(
#         pdf_buffer,
#         media_type="application/pdf",
#         headers={"Content-Disposition": f"inline; filename=invoice_{invoice.id}.pdf"}
#     )  # this works well. I only need to delete the InvoiceModel (db) and the relationship between the invoice and the user and uncomment this for a single producr





@router.get("/invoices/{invoice_id}/contract", response_class=HTMLResponse)
def view_contract(invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice or invoice.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Invoice not found")

    html_content = f"""
    <html>
    <head>
        <title>Contract for Invoice #{invoice.id}</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 2rem; }}
            .header {{ margin-bottom: 2rem; }}
            .contract-text {{ white-space: pre-wrap; border: 1px solid #ccc; padding: 1rem; background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Contract for Invoice #{invoice.id}</h1>
            <p><strong>Client:</strong> {invoice.client_name} ({invoice.client_email})</p>
            <p><strong>Amount:</strong> ${invoice.amount}</p>
            <p><strong>Due:</strong> {invoice.due_date.strftime('%Y-%m-%d') if invoice.due_date else 'N/A'}</p>
        </div>
        <div class="contract-text">
            {invoice.contract_text or "No contract provided."}
            
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


# # Upadating the current invoices
# @router.get("/invoices/{invoice_id}/edit", response_class=HTMLResponse)
# def edit_invoice(invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
#     invoice = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == current_user.id).first()
#     if not invoice:
#         raise HTTPException(status_code=404, detail="Invoice not found")
    
#     # Fetch invoice items
#     items = db.query(InvoiceItem).filter(InvoiceItem.invoice_id == invoice.id).all()

#     html_form = f"""
#     <html>
#     <head>
#     <title>Edit Invoice #{invoice.id}</title>
#     <style>
#         body {{
#             font-family: 'Segoe UI', sans-serif;
#             padding: 4rem;
#             background: #f9fafb;
#             color: #111827;
#         }}
#         form {{
#             background: white;
#             padding: 2rem;
#             border-radius: 8px;
#             box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
#         }}
#         h1 {{
#             font-size: 1.5rem;
#             margin-bottom: 1rem;
#         }}
#         input, textarea, select {{
#             width: 100%;
#             padding: 0.75rem;
#             margin-top: 0.25rem;
#             margin-bottom: 1rem;
#             border: 1px solid #d1d5db;
#             border-radius: 6px;
#         }}
#         .item-row {{
#             display: flex;
#             gap: 1rem;
#             align-items: center;
#             margin-bottom: 1rem;
#         }}
#         .item-row input {{
#             flex: 1;
#         }}
#         .item-actions {{
#             position: relative;
#         }}
#         .item-actions button {{
#             background-color: #ef4444;
#             color: white;
#             border: none;
#             padding: 0.5rem 0.75rem;
#             border-radius: 6px;
#             cursor: pointer;
#         }}
#         .add-button, .submit-button {{
#             background-color: #2563eb;
#             color: white;
#             padding: 0.75rem 1.5rem;
#             border: none;
#             border-radius: 6px;
#             cursor: pointer;
#         }}
#         .add-button:hover, .submit-button:hover {{
#             background-color: #1d4ed8;
#         }}
#     </style>
#     </head>
#     <body>
#     <h1>Edit Invoice #{invoice.id}</h1>
#     <form method="post" action="/invoices/{invoice.id}/edit">
#         <label>Title</label>
#         <input type="text" name="title" value="{invoice.title}" required />

#         <label>Client Name</label>
#         <input type="text" name="client_name" value="{invoice.client_name}" required />

#         <label>Client Email</label>
#         <input type="email" name="client_email" value="{invoice.client_email}" required />

#         <label>Due Date</label>
#         <input type="date" name="due_date" value="{invoice.due_date.strftime('%Y-%m-%d')}" required />

#         <label>Contract</label>
#         <textarea name="contract_text" rows="5">{invoice.contract_text or ''}</textarea>

#         <label>Status</label>
#         <select name="status" required>
#             <option value="draft" {"selected" if invoice.status.value == "draft" else ""}>Draft</option>
#             <option value="sent" {"selected" if invoice.status.value == "sent" else ""}>Sent</option>
#             <option value="paid" {"selected" if invoice.status.value == "paid" else ""}>Paid</option>
#         </select>

#         <h3>Invoice Items</h3>
#         <div id="items-container">
#             {''.join([f"""
#             <div class="item-row">
#                 <input type="hidden" name="item_id[]" value="{item.id}" />
#                 <input type="text" name="description[]" value="{item.description}" placeholder="Description" required />
#                 <input type="number" name="quantity[]" value="{item.quantity}" placeholder="Quantity" required />
#                 <input type="number" step="0.01" name="unit_price[]" value="{item.unit_price}" placeholder="Unit Price" required />
#                 <div class="item-actions">
#                     <button type="button" onclick="this.parentElement.parentElement.remove()">Delete</button>
#                 </div>
#             </div>""" for item in items])}
#         </div>

#         <button type="button" class="add-button" onclick="addItem()">Add Item</button>
#         <br/><br/>
#         <button type="submit" class="submit-button">Update Invoice</button>
#     </form>

#     <script>
#     function addItem() {{
#         const container = document.getElementById('items-container');
#         const div = document.createElement('div');
#         div.classList.add('item-row');
#         div.innerHTML = `
#             <input type="hidden" name="item_id[]" value="" />
#             <input type="text" name="description[]" placeholder="Description" required />
#             <input type="number" name="quantity[]" placeholder="Quantity" required />
#             <input type="number" step="0.01" name="unit_price[]" placeholder="Unit Price" required />
#             <div class="item-actions">
#                 <button type="button" onclick="this.parentElement.parentElement.remove()">Delete</button>
#             </div>
#         `;
#         container.appendChild(div);
#     }}
#     </script>
#     </body>
#     </html>
#     """

#     return HTMLResponse(content=html_form)

@router.get("/invoices/{invoice_id}/edit", response_class=HTMLResponse)
def edit_invoice(invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == current_user.id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    items = db.query(InvoiceItem).filter(InvoiceItem.invoice_id == invoice.id).all()

    html_form = f"""
    <html>
    <head>
        <title>Edit Invoice #{invoice.id}</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 900px;
                margin: auto;
                padding: 2rem;
                background-color: #f9f9f9;
                color: #333;
            }}
            h1 {{
                text-align: center;
                margin-bottom: 2rem;
            }}
     
            input, textarea, select {{
                width: 100%;
                padding: 0.5rem;
                margin-top: 0.3rem;
                margin-bottom: 1rem;
                border: 1px solid #ccc;
                border-radius: 5px;
                font-size: 1rem;
            }}
            .item-row {{
                display: flex;
                gap: 1rem;
                align-items: center;
                justify-content: center
                margin-bottom: 1rem;
                background: #fff;
                padding: 1rem;
                border-radius: 8px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            }}
            .item-row > div {{
                flex: 1;
            }}
            .item-row button {{
                background-color: #dc2626;
                color: white;
                border: none;
                padding: 0.5rem 1rem;
              
                border-radius: 5px;
                cursor: pointer;
            }}
            .item-row button:hover {{
                background-color: #b91c1c;
            }}
            .actions {{
                text-align: right;
                margin-top: 2rem;
            }}
            .actions button {{
                background-color: #2563eb;
                color: white;
                padding: 0.7rem 1.4rem;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 1rem;
            }}
            .actions button:hover {{
                background-color: #1e40af;
          
            }}
        </style>
    </head>
    <body>
        <h1>Edit Invoice #{invoice.id}</h1>
        <form method="post" action="/invoices/{invoice.id}/edit">
            <label>Title</label>
            <input type="text" name="title" value="{invoice.title}" required />

            <label>Client Name</label>
            <input type="text" name="client_name" value="{invoice.client_name}" required />

            <label>Client Email</label>
            <input type="email" name="client_email" value="{invoice.client_email}" required />

            <label>Due Date</label>
            <input type="date" name="due_date" value="{invoice.due_date.strftime('%Y-%m-%d')}" required />

            <label>Contract</label>
            <textarea name="contract_text" rows="4">{invoice.contract_text or ''}</textarea>

            <label>Status</label>
            <select name="status" required>
                <option value="draft" {"selected" if invoice.status.value == "draft" else ""}>Draft</option>
                <option value="sent" {"selected" if invoice.status.value == "sent" else ""}>Sent</option>
                <option value="paid" {"selected" if invoice.status.value == "paid" else ""}>Paid</option>
            </select> 

            <h3>Invoice Items</h3>
            <div id="items-container">
            
                <div class="item-row" style="border-bottom: 1px solid gray; padding:10px;">
                
                    <div> 
                      <h3>Description</h3>
                    </div>
                    <div>
                         <h3>Quantity</h3>
                    </div>
                    <div>
                         <h3>Price</h3>
                    </div>
                    
                    <button type="hidden" style="background-color: white"> </button>
    
                </div>
            
                {''.join([f"""
                <div class="item-row">
                    <input type="hidden" name="item_id[]" value="{item.id}" />
                    <div> 
                        <input type="text" name="description[]" value="{item.description}" placeholder="Description"  required />
                    </div>
                    <div>
                        <input type="number" name="quantity[]" value="{item.quantity}"  placeholder="Quantity" required />
                    </div>
                    <div>
                        <input type="number" step="0.01" name="unit_price[]" value="{item.unit_price}" placeholder="Price" required />
                    </div>
                    
                    <button type="button" onclick="removeItem(this)">Delete</button>
    
                </div>""" for item in items])}
            </div>

            <div class="actions">
                <button type="button" onclick="addItem()">Add Item</button>
            </div>
ui
            <div class="actions">
                <button type="submit">Update Invoice</button>
            </div>
        </form>

        <script>
        function addItem() {{
            const container = document.getElementById("items-container");
            const div = document.createElement("div");
            div.classList.add("item-row");
            div.innerHTML = `
                <input type="hidden" name="item_id[]" value="" />
                <div>
                    <input type="text" name="description[]" placeholder="Description" required />
                </div>
                <div>
              
                    <input type="number" name="quantity[]" placeholder="Quantity" required />
                </div>
                <div>
     
                    <input type="number" step="0.01" name="unit_price[]" placeholder="Price" required />
                </div>
                <button type="button" onclick="removeItem(this)">Delete</button>
            `;
            container.appendChild(div);
        }}

        function removeItem(button) {{
            const row = button.closest(".item-row");
            const itemIdInput = row.querySelector('input[name="item_id[]"]');
            if (itemIdInput && itemIdInput.value) {{
                const hidden = document.createElement("input");
                hidden.type = "hidden";
                hidden.name = "deleted_item_ids[]";
                hidden.value = itemIdInput.value;
                document.querySelector("form").appendChild(hidden);
            }}
            row.remove();
        }}
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_form)




# @router.post("/invoices/{invoice_id}/edit")
# async def update_invoice(
#     request: Request,
#     invoice_id: int,
#     title: str = Form(...),
#     client_name: str = Form(...),
#     client_email: str = Form(...),
#     due_date: str = Form(...),
#     contract_text: str = Form(""),
#     status: str = Form(...),
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
    
#     form = await request.form()

#     invoice = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == current_user.id).first()
#     if not invoice:
#         raise HTTPException(status_code=404, detail="Invoice not found")

#     invoice.title = title
#     invoice.client_name = client_name
#     invoice.client_email = client_email
#     invoice.due_date = datetime.strptime(due_date, "%Y-%m-%d")
#     invoice.contract_text = contract_text
#     invoice.status= status


#     # Calculate the new total amount based on the items
#     total_amount = 0.0
#     for key in form.keys():
#         if key.startswith("description_"):
#             item_id = key.split("_")[1]
#             description = form.get(f"description_{item_id}")
#             quantity = int(form.get(f"quantity_{item_id}"))
#             unit_price = float(form.get(f"unit_price_{item_id}"))

#             # Update existing item or create new one
#             item = db.query(InvoiceItem).filter(InvoiceItem.id == item_id).first()
#             if item:
#                 item.description = description
#                 item.quantity = quantity
#                 item.unit_price = unit_price
#             else:
#                 new_item = InvoiceItem(
#                     invoice_id=invoice.id,
#                     description=description,
#                     quantity=quantity,
#                     unit_price=unit_price
#                 )
#                 db.add(new_item)
            
#             # Add to total amount
#             total_amount += quantity * unit_price

#     # Update the invoice total amount
#     invoice.amount = total_amount

#     db.commit()
#     return RedirectResponse(url=f"/invoices/{invoice.id}/contract", status_code=302)



# @router.post("/invoices/{invoice_id}/edit")
# async def update_invoice(
#     request: Request,
#     invoice_id: int,
#     title: str = Form(...),
#     client_name: str = Form(...),
#     client_email: str = Form(...),
#     due_date: str = Form(...),
#     contract_text: str = Form(""),
#     status: str = Form(...),
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     form = await request.form()

#     invoice = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == current_user.id).first()
#     if not invoice:
#         raise HTTPException(status_code=404, detail="Invoice not found")

#     invoice.title = title
#     invoice.client_name = client_name
#     invoice.client_email = client_email
#     invoice.due_date = datetime.strptime(due_date, "%Y-%m-%d")
#     invoice.contract_text = contract_text
#     invoice.status = status

#     # Fetch and update items
#     descriptions = form.getlist("description[]")
#     quantities = form.getlist("quantity[]")
#     unit_prices = form.getlist("unit_price[]")
#     item_ids = form.getlist("item_id[]")

#     existing_items = {str(item.id): item for item in invoice.items}
#     new_total = 0.0

#     for i in range(len(descriptions)):
#         desc = descriptions[i]
#         qty = int(quantities[i])
#         price = float(unit_prices[i])
#         item_id = item_ids[i]

#         if item_id and item_id in existing_items:
#             item = existing_items[item_id]
#             item.description = desc
#             item.quantity = qty
#             item.unit_price = price
#         else:
#             new_item = InvoiceItem(
#                 invoice_id=invoice.id,
#                 description=desc,
#                 quantity=qty,
#                 unit_price=price
#             )
#             db.add(new_item)

#         new_total += qty * price

#     invoice.amount = new_total
#     db.commit()

#     return RedirectResponse(url=f"/invoices", status_code=302)



@router.post("/invoices/{invoice_id}/edit")
async def update_invoice(
    request: Request,
    invoice_id: int,
    title: str = Form(...),
    client_name: str = Form(...),
    client_email: str = Form(...),
    due_date: str = Form(...),
    contract_text: str = Form(""),
    status: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    form = await request.form()

    invoice = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == current_user.id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    invoice.title = title
    invoice.client_name = client_name
    invoice.client_email = client_email
    invoice.due_date = datetime.strptime(due_date, "%Y-%m-%d")
    invoice.contract_text = contract_text
    invoice.status = status

    # Handle deleted items
    deleted_ids = form.getlist("deleted_item_ids[]")
    for del_id in deleted_ids:
        item = db.query(InvoiceItem).filter(InvoiceItem.id == int(del_id), InvoiceItem.invoice_id == invoice.id).first()
        if item:
            db.delete(item)

    # Update or add new items
    ids = form.getlist("item_id[]")
    descriptions = form.getlist("description[]")
    quantities = form.getlist("quantity[]")
    unit_prices = form.getlist("unit_price[]")

    total = 0.0
    for i in range(len(descriptions)):
        item_id = ids[i]
        description = descriptions[i]
        quantity = int(quantities[i])
        unit_price = float(unit_prices[i])
        total += quantity * unit_price

        if item_id:
            item = db.query(InvoiceItem).filter(InvoiceItem.id == int(item_id)).first()
            if item:
                item.description = description
                item.quantity = quantity
                item.unit_price = unit_price
        else:
            new_item = InvoiceItem(
                invoice_id=invoice.id,
                description=description,
                quantity=quantity,
                unit_price=unit_price
            )
            db.add(new_item)

    invoice.amount = total
    db.commit()
    return RedirectResponse(url=f"/invoices", status_code=302)




@router.patch("/invoices/{invoice_id}/status")
def update_status(invoice_id: int, status: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    invoice = db.query(Invoice).filter_by(id=invoice_id, user_id=current_user.id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    invoice.status = status
    db.commit()
    return {"message": "Status updated"}





# @router.post("/upload-pdf/")
# async def upload_pdf(file: UploadFile = File(...)):
#     file_location = os.path.join(UPLOAD_DIRECTORY, file.filename)
#     with open(file_location, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)
#     return {"info": f"file '{file.filename}' saved at '{file_location}'"}



# # Add this after all route registrations
# print("Registered routes:")
# for route in router.routes:
#     print(f"{route.path} ({', '.join(route.methods)})")

# Add this AFTER all route registrations
print("\n=== invoices Routes ===")
for route in router.routes:
    if hasattr(route, "methods"):
        print(f"{route.path} ({', '.join(route.methods)})")
    elif isinstance(route, Mount):
        print(f"[MOUNT] {route.path} -> {route.name}")
print("=======================\n")