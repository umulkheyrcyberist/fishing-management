import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from decimal import Decimal
from app import db
from models.purchase import Purchase
from models.supplier import Supplier
from models.fish import Fish
from services.inventory_service import InventoryService
from services.report_service import ReportService
from models.activity_log import ActivityLog

purchases_bp = Blueprint('purchases', __name__, url_prefix='/purchases')


@purchases_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    pagination = Purchase.query.order_by(Purchase.purchase_date.desc()).paginate(page=page, per_page=20)
    suppliers = Supplier.query.filter(Supplier.status == 'Active').all()
    fishes = Fish.query.filter(Fish.is_active == True).all()
    return render_template('purchases.html', pagination=pagination, suppliers=suppliers, fishes=fishes)


@purchases_bp.route('/add', methods=['POST'])
@login_required
def add():
    p_num = f"PUR-{Purchase.query.count() + 1001}"
    supplier_id = int(request.form.get('supplier_id'))
    fish_id = int(request.form.get('fish_id'))
    quantity = Decimal(request.form.get('quantity', '1.00'))
    weight_kg = Decimal(request.form.get('weight_kg', '0.00'))
    unit_cost = Decimal(request.form.get('unit_cost', '0.00'))
    paid_amount = Decimal(request.form.get('paid_amount', '0.00'))
    notes = request.form.get('notes')

    total_cost = weight_kg * unit_cost
    balance = total_cost - paid_amount

    if balance <= 0:
        status = 'Paid'
    elif paid_amount > 0:
        status = 'Partial'
    else:
        status = 'Unpaid'

    try:
        purchase = Purchase(
            purchase_number=p_num,
            supplier_id=supplier_id,
            fish_id=fish_id,
            quantity=quantity,
            weight_kg=weight_kg,
            unit_cost=unit_cost,
            total_cost=total_cost,
            paid_amount=paid_amount,
            balance=balance,
            payment_status=status,
            notes=notes,
            user_id=current_user.id
        )
        db.session.add(purchase)

        # Update Inventory
        InventoryService.record_stock_in(
            fish_id=fish_id,
            quantity=quantity,
            weight_kg=weight_kg,
            unit_cost=unit_cost,
            reference=p_num,
            user_id=current_user.id,
            notes=f"Purchase from supplier #{supplier_id}"
        )

        # Update Supplier Credit Balance
        supplier = Supplier.query.get(supplier_id)
        supplier.current_balance += balance

        log = ActivityLog(
            user_id=current_user.id,
            action='PURCHASE',
            module='PURCHASES',
            description=f'Created purchase {p_num} for {weight_kg}KG',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()

        flash('Purchase transaction completed successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Transaction failed: {str(e)}', 'danger')

    return redirect(url_for('purchases.index'))


@purchases_bp.route('/<int:id>/pdf')
@login_required
def invoice_pdf(id):
    purchase = Purchase.query.get_or_404(id)
    filename = f"Purchase_Invoice_{purchase.purchase_number}.pdf"
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

    header_data = {
        'Purchase Number': purchase.purchase_number,
        'Date': purchase.purchase_date.strftime('%Y-%m-%d %H:%M'),
        'Supplier': purchase.supplier.name,
        'Payment Status': purchase.payment_status
    }

    headers = ['Fish Item', 'Qty', 'Weight (KG)', 'Unit Cost', 'Total Cost']
    rows = [[
        purchase.fish.name,
        str(purchase.quantity),
        f"{purchase.weight_kg} KG",
        f"${purchase.unit_cost}",
        f"${purchase.total_cost}"
    ]]

    summary_data = {
        'Total Cost': f"${purchase.total_cost}",
        'Paid Amount': f"${purchase.paid_amount}",
        'Balance Due': f"${purchase.balance}"
    }

    ReportService.generate_pdf_invoice(filepath, "PURCHASE INVOICE", header_data, headers, rows, summary_data)
    return send_file(filepath, as_attachment=True)