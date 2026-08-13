import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from decimal import Decimal
from app import db
from models.sale import Sale
from models.customer import Customer
from models.fish import Fish
from models.inventory import Inventory
from services.inventory_service import InventoryService
from services.report_service import ReportService
from models.activity_log import ActivityLog

sales_bp = Blueprint('sales', __name__, url_prefix='/sales')


@sales_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    pagination = Sale.query.order_by(Sale.sale_date.desc()).paginate(page=page, per_page=20)
    customers = Customer.query.filter(Customer.status == 'Active').all()
    fishes = Fish.query.filter(Fish.is_active == True).all()
    return render_template('sales.html', pagination=pagination, customers=customers, fishes=fishes)


@sales_bp.route('/add', methods=['POST'])
@login_required
def add():
    inv_num = f"INV-{Sale.query.count() + 1001}"
    customer_id = int(request.form.get('customer_id'))
    fish_id = int(request.form.get('fish_id'))
    quantity = Decimal(request.form.get('quantity', '1.00'))
    weight_kg = Decimal(request.form.get('weight_kg', '0.00'))
    unit_price = Decimal(request.form.get('unit_price', '0.00'))
    discount = Decimal(request.form.get('discount', '0.00'))
    paid_amount = Decimal(request.form.get('paid_amount', '0.00'))
    notes = request.form.get('notes')

    subtotal = weight_kg * unit_price
    total = subtotal - discount

    # Fetch COGS based on average cost in inventory
    inv = Inventory.query.filter_by(fish_id=fish_id).first()
    cogs = weight_kg * (inv.avg_unit_cost if inv else Decimal('0.00'))

    balance = total - paid_amount

    if balance <= 0:
        status = 'Paid'
    elif paid_amount > 0:
        status = 'Partial'
    else:
        status = 'Credit'

    # Check stock availability
    if not current_user.has_role('OWNER') and (not inv or inv.weight_kg_in_stock < weight_kg):
        flash(f'Insufficient stock. Available: {inv.weight_kg_in_stock if inv else 0} KG', 'danger')
        return redirect(url_for('sales.index'))

    try:
        sale = Sale(
            invoice_number=inv_num,
            customer_id=customer_id,
            fish_id=fish_id,
            quantity=quantity,
            weight_kg=weight_kg,
            unit_price=unit_price,
            discount=discount,
            total=total,
            cogs=cogs,
            paid_amount=paid_amount,
            balance=balance,
            payment_status=status,
            notes=notes,
            user_id=current_user.id
        )
        db.session.add(sale)

        # Update Inventory
        InventoryService.record_stock_out(
            fish_id=fish_id,
            quantity=quantity,
            weight_kg=weight_kg,
            reference=inv_num,
            user_id=current_user.id,
            allow_negative=current_user.has_role('OWNER')
        )

        # Update Customer Credit Balance
        customer = Customer.query.get(customer_id)
        customer.current_balance += balance

        log = ActivityLog(
            user_id=current_user.id,
            action='SALE',
            module='SALES',
            description=f'Created sale invoice {inv_num} for ${total}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()

        flash('Sales invoice created successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Sale creation failed: {str(e)}', 'danger')

    return redirect(url_for('sales.index'))


@sales_bp.route('/<int:id>/pdf')
@login_required
def invoice_pdf(id):
    sale = Sale.query.get_or_404(id)
    filename = f"Sales_Invoice_{sale.invoice_number}.pdf"
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

    header_data = {
        'Invoice Number': sale.invoice_number,
        'Date': sale.sale_date.strftime('%Y-%m-%d %H:%M'),
        'Customer': sale.customer.full_name,
        'Payment Status': sale.payment_status
    }

    headers = ['Fish Item', 'Qty', 'Weight (KG)', 'Unit Price', 'Total']
    rows = [[
        sale.fish.name,
        str(sale.quantity),
        f"{sale.weight_kg} KG",
        f"${sale.unit_price}",
        f"${sale.total}"
    ]]

    summary_data = {
        'Discount': f"${sale.discount}",
        'Total Amount': f"${sale.total}",
        'Paid Amount': f"${sale.paid_amount}",
        'Balance Due': f"${sale.balance}"
    }

    ReportService.generate_pdf_invoice(filepath, "SALES INVOICE", header_data, headers, rows, summary_data)
    return send_file(filepath, as_attachment=True)